"""
Safety policy for a brain that can touch the whole laptop.

Three tiers decide what happens to every tool call:

    SAFE    read-only, runs immediately            (list files, system status)
    ACT     changes UI state, easy to undo, runs   (open app, type, click)
    DANGER  destructive or hard to undo, the user  (delete, kill, shutdown,
            must say yes first                      write file, arbitrary shell)
    BLOCKED never runs, no confirmation possible   (format disk, wipe system)

Plus a kill switch (`halt()`): once set, every tool call is refused until
`resume()`. Every decision is written to an audit log.
"""

from __future__ import annotations

import re
import threading
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable


class Risk(str, Enum):
    SAFE = "safe"
    ACT = "act"
    DANGER = "danger"
    BLOCKED = "blocked"


class Decision(str, Enum):
    ALLOW = "allow"
    CONFIRM = "confirm"
    DENY = "deny"


# ---------------------------------------------------------------------------
# Shell command classification
# ---------------------------------------------------------------------------

# Never run, whatever the user says. These are the "one typo destroys the
# machine" and "classic malware move" families.
_BLOCKED_SHELL_PATTERNS = [
    r"\bformat(-volume)?\b\s+[a-z]:",              # format c:
    r"\bformat-volume\b",
    r"\bdiskpart\b",
    r"\bclear-disk\b|\binitialize-disk\b|\bremove-partition\b",
    r"\bbcdedit\b",
    r"\bcipher\b\s+/w",
    r"\bvssadmin\b.*\bdelete\b",
    r"\bwbadmin\b.*\bdelete\b",
    r"\b(rm|del|erase|rd|rmdir|remove-item)\b[^|;&]*\b[a-z]:\\?(\s|$|\*)",          # whole drive
    r"\b(rm|del|erase|rd|rmdir|remove-item)\b[^|;&]*(\\windows\b|system32|\\program files|\\users\\?(\s|$|\*))",
    r"\brm\s+-[a-z]*r[a-z]*f?\s+(/|~|\$home|\$env:userprofile)(\s|$)",
    r"\breg(\.exe)?\s+delete\s+hk(lm|cr|u\b|ey_local_machine|ey_classes_root)",
    r"\bremove-item\b[^|;&]*\bhk(lm|cr):",
    r"\bset-mppreference\b|\bdisablerealtimemonitoring\b",
    r"\bset-executionpolicy\b",
    r"-e(nc|ncodedcommand)?\s+[a-z0-9+/=]{20,}",    # encoded payloads
    r"\b(iwr|irm|invoke-webrequest|invoke-restmethod|curl|wget)\b[^|;&]*\|\s*(iex|invoke-expression)\b",
    r"\b(iex|invoke-expression)\b\s*\(?\s*\(?\s*new-object\s+net\.webclient",
    r"\bnet\s+(user|localgroup)\b.*(/add|/delete)",
    r"\bnetsh\b.*\bfirewall\b.*\b(off|disable)\b",
    r"\btakeown\b|\bicacls\b.*\bgrant\b.*everyone",
    r"\bmimikatz\b|\bsekurlsa\b|\blsass\b",
]

# A command made only of these verbs is read-only and runs without asking.
_SAFE_SHELL_VERBS = {
    "get-childitem", "dir", "ls", "gci", "get-content", "cat", "type", "gc",
    "get-process", "ps", "gps", "tasklist", "get-service", "gsv",
    "get-date", "date", "get-location", "pwd", "gl", "hostname", "whoami",
    "ipconfig", "systeminfo", "ver", "echo", "write-output", "write-host",
    "get-item", "gi", "get-itemproperty", "test-path", "resolve-path",
    "get-volume", "get-psdrive", "get-disk", "get-computerinfo",
    "get-ciminstance", "get-wmiobject", "get-netadapter", "get-netipaddress",
    "get-nettcpconnection", "test-connection", "ping", "nslookup", "tracert",
    "get-command", "get-help", "get-module", "get-history", "get-clipboard",
    "get-filehash", "get-acl", "get-eventlog", "get-winevent", "get-hotfix",
    "get-scheduledtask", "get-printer", "get-pnpdevice", "get-startapps",
    "get-appxpackage", "get-package", "get-counter", "get-variable", "get-host", "get-culture", "get-timezone",
    "get-netipconfiguration", "get-netconnectionprofile", "join-path", "split-path", "compare-object", "start-sleep",
    "where", "where.exe", "tree", "findstr", "select-string", "sls",
    "powercfg",  # only with query flags, checked below
    "nvidia-smi", "python", "pip", "git", "node", "npm",  # only with query flags, checked below
}

# Pipeline stages that only reshape output.
_SAFE_PIPE_VERBS = {
    "select-object", "select", "where-object", "?", "sort-object", "sort",
    "measure-object", "measure", "format-table", "ft", "format-list", "fl",
    "group-object", "group", "foreach-object", "%", "out-string", "convertto-json",
    "select-string", "sls", "findstr", "more", "convertto-csv", "out-null", "get-unique", "get-member",
}

# Verbs in the safe list that are only safe with read-only arguments.
_QUERY_ONLY = {
    "powercfg": re.compile(r"^\s*powercfg(\.exe)?\s+/(q|query|l|list|a|batteryreport|getactivescheme)\b", re.I),
    "ipconfig": re.compile(r"^\s*ipconfig(\.exe)?\s*(/all)?\s*$", re.I),
    "python": re.compile(r"^\s*python\d?(\.exe)?\s+(--version|-V)\s*$", re.I),
    "pip": re.compile(r"^\s*pip\d?(\.exe)?\s+(list|show\b.*|--version|freeze)\s*$", re.I),
    "git": re.compile(r"^\s*git(\.exe)?\s+(?!.*\s--output)((status|log|diff|remote\s+-v|show|--version)\b|"
                      r"branch(\s+(-a|-r|-v|-vv|--all|--list|--show-current))*\s*$)", re.I),
    "node": re.compile(r"^\s*node(\.exe)?\s+(--version|-v)\s*$", re.I),
    "npm": re.compile(r"^\s*npm(\.cmd)?\s+(ls|list|--version|-v|outdated)\b", re.I),
}

# Anything that can write, even inside an otherwise read-only command.
_WRITE_HINTS = re.compile(
    r"(>{1,2})|\bout-file\b|\bset-content\b|\badd-content\b|\bnew-item\b|"
    r"\bremove-item\b|\bmove-item\b|\bcopy-item\b|\brename-item\b|"
    r"\bstart-process\b|\bstop-process\b|\binvoke-expression\b|\biex\b|"
    r"\binvoke-webrequest\b|\binvoke-restmethod\b|\bstart-bitstransfer\b|"
    r"\bset-\w+|\bnew-\w+|\bremove-\w+|\bstop-\w+|\brestart-\w+|\bclear-\w+|"
    r"\binstall-\w+|\buninstall-\w+|\bregister-\w+|\bunregister-\w+|"
    r"\$\(|`|&\s*\{|\.invoke\(",
    re.I,
)


_QUOTED = re.compile(r"""#|@['"]|'(?:[^']|\'\')*'|"(?:[^"`]|`.|"")*\"""", re.S)
_TO_NOWHERE = re.compile(r"[\d*]?>\s*(\$null|/dev/null)\b|2>&1", re.I)
# Reading a property or calling one of these changes nothing; any other method might ($file.Delete()).
_METHODS = {"tostring", "trim", "trimstart", "trimend", "split", "replace", "tolower", "toupper", "startswith", "endswith",
            "contains", "substring", "indexof", "padleft", "padright", "adddays", "addhours", "addminutes"}
_HARMLESS_TYPES = re.compile(r"\[math\]::\w+|\[datetime\]::(now|today|utcnow)\b|"
                             r"\[(int|long|double|string|bool|datetime|pscustomobject|ordered)\]", re.I)
_KEYWORDS = re.compile(r"^(?:(?:if|else|elseif|foreach|in|return|try|catch|finally|exit|break|continue)\b|!|-not\b)\s*", re.I)


def classify_shell(command: str) -> Risk:
    """Classify a PowerShell / cmd command. Unknown means DANGER (ask first):
    the allowlist is for skipping the question, never for skipping safety."""
    cmd = (command or "").strip()
    if not cmd:
        return Risk.BLOCKED
    low = cmd.lower()
    for pat in _BLOCKED_SHELL_PATTERNS:
        if re.search(pat, low):
            return Risk.BLOCKED
    return Risk.SAFE if _is_read_only(cmd) else Risk.DANGER


def _is_read_only(cmd: str) -> bool:
    """Every statement, also inside if { } and ( ), starts with a known
    read-only verb. Quoted text is set aside first: the | in 'ChatGPT|OpenAI'
    was read as a pipe and a plain lookup asked for permission."""
    texts: list[str] = []

    def set_aside(m):
        # Comments and here-strings could hide a line; "$(...)" runs code.
        if m[0][0] in "#@" or (m[0][0] == '"' and "$(" in m[0]):
            return "`"
        texts.append(m[0])
        return f"§{len(texts) - 1}§"
    if "§" in cmd or re.search("[‘’‚‛“”„]", cmd):      # PowerShell takes curly quotes as quotes
        return False
    s = _HARMLESS_TYPES.sub(" ", _TO_NOWHERE.sub(" ", _QUOTED.sub(set_aside, cmd)))
    if _WRITE_HINTS.search(s) or re.search(r"['\"]|::|\$\{|\$\w+:\w+\s*[-+]?=|\.\w+\s*[-+*/]?=", s) or \
            "&" in s.replace("&&", ""):
        return False
    if any(m.lower() not in _METHODS for m in re.findall(r"\.(\w+)\s*\(", s)):
        return False
    s = re.sub(r"\.\w+\s*\(", " (", s)
    s = re.sub(r"(?<=[{;\n])\s*(n|name|l|label|e|expression|mb|gb|count|path|size)\s*=", ";", s, flags=re.I)    # @{Name=...}
    s = re.sub(r"\$\w+\s*[-+*/]?=|(?<=\w)\s+in\s+", ";", s)       # what is assigned or looped over is a statement too
    for statement in re.split(r"[;\n{}()@]|&&|\|\|", s):
        for i, stage in enumerate(statement.split("|")):
            stage = stage.strip()
            while (m := _KEYWORDS.match(stage)) and m.end():
                stage = stage[m.end():]
            # A value or the rest of an expression, not a command (7z and /bin/rm are commands).
            if not stage or re.match(r"[$§\[\]]|\d+(\.\d+)?([kmgt]b)?(?![\w.])|[,+*/]([\s\d$§]|$)|-\w|-\s|\.\w", stage, re.I):
                if i and stage:
                    return False                                   # a pipe into something that is not a verb
                continue
            verb = re.match(r"[\w.\-?%]*", stage)[0].lower().removesuffix(".exe")
            if verb not in _SAFE_SHELL_VERBS and not (i and verb in _SAFE_PIPE_VERBS):
                return False
            if verb in ("foreach-object", "%") and len(stage) > len(verb):
                return False                                       # "| % Delete" calls a method by name
            checker = _QUERY_ONLY.get(verb)
            if checker and not checker.match(re.sub(r"§(\d+)§", lambda m: texts[int(m[1])][1:-1], stage)):
                return False
    return True


# What a command does, in words for the approval question. Read from the command
# itself, so the question cannot say less than the command does.
_EFFECTS = [
    ("delete files or data", r"remove-item|\b(rm|del|erase|rd|rmdir|rmtree|unlink|purge|truncate)\b|\.delete\b|clear-(recyclebin|content)|"
                             r"git\s+(clean|rm|reset\s+--hard|branch\s+-d|checkout\s+(--|\.))|\bdrop\s+(table|database)"),
    ("close running programs", r"stop-process|taskkill|\bkill\b|stop-service"),
    ("publish something online", r"git\s+push|gh\s+(pr|release|repo|issue)\s+(create|merge|edit|delete|comment)|(npm|twine|poetry)\s+(publish|upload)|"
                                 r"\b(vercel|gcloud|docker\s+push|kubectl)\b|-method\s+(post|put|patch|delete)"),
    ("install or remove software", r"\b(winget|choco|scoop|msiexec|npx)\b|\b(npm|pnpm|yarn)\s+(i|install|add|ci|uninstall|remove)\b|"
                                   r"pip\d?\s+(install|uninstall)|\b(un)?install-\w+|add-appxpackage"),
    ("download from the internet", r"invoke-(webrequest|restmethod)|\b(iwr|irm|curl|wget)\b|bitstransfer|git\s+(clone|pull|fetch)|gh\s+repo\s+clone"),
    ("change Windows settings", r"set-(itemproperty|service|net\w+|timezone|culture)|\breg(\.exe)?\s+(add|import)|\bpowercfg\b|\bnetsh\b|schtasks|"
                                r"scheduledtask|\bsetx\b|(start|restart)-(service|computer)"),
    ("save work in git", r"git\s+(add|commit|merge|rebase|checkout|switch|stash|tag|branch|init|restore|cherry-pick|reset|revert|config)"),
    ("create or change files", r"new-item|\b(mkdir|md|ni|touch|cp|copy|mv|move|ren|sed\s+-i|robocopy|xcopy)\b|(set|add)-content|out-file|"
                               r"\b(copy|move|rename)-item|expand-archive|compress-archive|\btee\b|writealltext|>"),
    ("open a program", r"start-process|invoke-item|\bstart\b|\bii\b"),
    ("run a script or program", r"\b(npm|pnpm|yarn)\s+(run|test|start|exec)|\b(python\d?|py|node|pytest|powershell|pwsh|bash|cmd|deno|bun|cargo|go|make|dotnet|java)\b|\.(ps1|bat|sh|exe)\b"),
]
# One yes never stretches to a second one of these.
ONE_SHOT = {"delete files or data", "close running programs", "publish something online"}


def shell_effects(command: str) -> set[str]:
    low = _TO_NOWHERE.sub(" ", (command or "").lower())
    found = {words for words, pattern in _EFFECTS if re.search(pattern, low)}
    return found or {f"run “{(re.findall(r'[a-z][a-z0-9_.-]+', low) or ['something'])[0]}”"}


def plain_list(words) -> str:
    """In the order above, so the most serious comes first."""
    order = [w for w, _ in _EFFECTS]
    words = sorted(words, key=lambda w: order.index(w) if w in order else len(order))
    return " and ".join([", ".join(words[:-1]), words[-1]] if len(words) > 1 else words)


# ---------------------------------------------------------------------------
# Confirmation + kill switch
# ---------------------------------------------------------------------------

_YES = {
    "yes", "y", "yep", "yeah", "yup", "ok", "okay", "sure", "confirm", "do it",
    "go ahead", "go", "proceed", "please do", "yes please",
    # Nepali / Romanized Nepali
    "ho", "hunchha", "huncha", "hunxa", "has", "hajur", "gara", "garnus", "thik cha", "thik chha",
    "हो", "हुन्छ", "हस्", "हस", "हजुर", "गर", "गर्नुस्", "गर्नुस", "ठिक छ", "ठीक छ",
}
_NO = {
    "no", "n", "nope", "nah", "cancel", "stop", "don't", "dont", "abort",
    "never mind", "nevermind", "no thanks",
    "hoina", "haina", "nai", "nagara", "pardaina", "bhayo", "chhadideu",
    "होइन", "हैन", "नाइँ", "नाई", "नगर", "नगर्नुस्", "पर्दैन", "रद्द", "रद्द गर",
}


def _norm_reply(text: str) -> str:
    return re.sub(r"[\s\.\!\?,।]+$", "", (text or "").strip().lower())


# Exact-match only turned "Yes, please send it" and "go ahead, it's good to
# send" into new requests, and the confirmation was asked again and again.
_YES_HINT = re.compile(r"\b(yes|yeah|yep|yup|ok|okay|sure|confirm|go ahead|proceed|do it|send it|"
                       r"looks good|it'?s good|good to (go|send)|ho|huncha|hunchha|thik cha|हो|हुन्छ|ठीक छ)\b", re.I)
_NO_HINT = re.compile(r"\b(no|nope|nah|cancel|stop|don'?t|do not|abort|wait|hold on|not yet|never ?mind|"
                      r"hoina|haina|nagara|होइन|नगर|रद्द)\b", re.I)
# "okay, what's the weather?" must not approve a pending send.
_QUESTION = re.compile(r"\?|\b(what|who|where|when|why|how|which)\b", re.I)


# A yes may carry only confirmation words: "yes, delete everything else too"
# must not approve anything, it adds a new instruction.
_CONFIRM_WORDS = {
    "yes", "yeah", "yep", "yup", "ok", "okay", "sure", "confirm", "confirmed", "go", "ahead", "proceed",
    "do", "it", "its", "it's", "is", "send", "please", "pls", "this", "that", "the", "email", "mail",
    "good", "looks", "fine", "great", "perfect", "to", "now", "right", "just", "all", "set", "thanks",
    "thank", "you", "alright", "correct", "hajur", "ho", "huncha", "hunchha", "thik", "cha", "chha",
}


def is_yes(text: str) -> bool:
    t = _norm_reply(text)
    if t in _YES:
        return True
    words = re.findall(r"[a-z']+", t)
    return (bool(words) and bool(_YES_HINT.search(t)) and not _NO_HINT.search(t)
            and not _QUESTION.search(t) and all(w in _CONFIRM_WORDS for w in words))


def is_plain_no(text: str) -> bool:
    """Only a no ("cancel", "no thanks"), with nothing else to act on."""
    return _norm_reply(text) in _NO


def is_no(text: str) -> bool:
    t = _norm_reply(text)
    if t in _NO:
        return True
    # Mixed ("don't send it", "yes, no wait") counts as no: the safe side before a send.
    return len(t.split()) <= 8 and bool(_NO_HINT.search(t))


@dataclass
class PendingAction:
    id: str
    tool: str
    arguments: dict[str, Any]
    summary: str
    source: str
    created: float = field(default_factory=time.time)


class Policy:
    def __init__(self, confirm_timeout_sec: int = 120,
                 audit: Callable[[dict], None] | None = None):
        self.confirm_timeout_sec = confirm_timeout_sec
        self._audit = audit
        self._lock = threading.Lock()
        self._halted = False
        self._pending: dict[str, PendingAction] = {}  # keyed by source

    # --- kill switch ---
    @property
    def halted(self) -> bool:
        return self._halted

    def halt(self, who: str = "user") -> None:
        with self._lock:
            self._halted = True
            self._pending.clear()
        self.audit({"event": "halt", "source": who})

    def resume(self, who: str = "user") -> None:
        with self._lock:
            self._halted = False
        self.audit({"event": "resume", "source": who})

    # --- decisions ---
    def decide(self, risk: Risk) -> Decision:
        if self._halted or risk == Risk.BLOCKED:
            return Decision.DENY
        if risk == Risk.DANGER:
            return Decision.CONFIRM
        return Decision.ALLOW

    # --- pending confirmations (one per source) ---
    def set_pending(self, tool: str, arguments: dict, summary: str,
                    source: str) -> PendingAction:
        action = PendingAction(id=uuid.uuid4().hex[:8], tool=tool,
                               arguments=dict(arguments), summary=summary,
                               source=source)
        with self._lock:
            self._pending[source] = action
        return action

    def get_pending(self, source: str) -> PendingAction | None:
        with self._lock:
            action = self._pending.get(source)
            if action and time.time() - action.created > self.confirm_timeout_sec:
                self._pending.pop(source, None)
                return None
            return action

    def pop_pending(self, source: str) -> PendingAction | None:
        action = self.get_pending(source)
        if action:
            with self._lock:
                self._pending.pop(source, None)
        return action

    # --- audit ---
    def audit(self, record: dict) -> None:
        if self._audit:
            try:
                self._audit(record)
            except Exception:
                pass  # logging must never break a tool call
