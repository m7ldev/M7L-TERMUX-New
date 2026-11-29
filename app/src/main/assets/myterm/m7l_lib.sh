# M7L TEAM - shared helpers for tool scripts (sourced by every run.sh)
R="\e[31m"; G="\e[32m"; Y="\e[33m"; B="\e[34m"; M="\e[35m"; C="\e[36m"; W="\e[0m"; BOLD="\e[1m"
M7L_SRC="$HOME/.m7l/src"
export PATH="$HOME/go/bin:$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
mkdir -p "$M7L_SRC"

# Work inside the folder chosen with the 📁 button; otherwise Download/M7L TERMUX.
m7l_out() {
    local here="$1"
    if [ "$PWD" = "$here" ] || [ "$PWD" = "$HOME" ]; then
        local d="/sdcard/Download/M7L TERMUX"
        if mkdir -p "$d" 2>/dev/null && touch "$d/.m7l" 2>/dev/null; then
            rm -f "$d/.m7l"
        else
            d="$HOME/M7L TERMUX"; mkdir -p "$d"
            echo -e "${Y}[M7L] No storage permission: saving to ~/M7L TERMUX (allow Files in Settings → Permissions)${W}"
        fi
        cd "$d" || return
    fi
    M7L_OUT="$PWD"
}

m7l_banner() {
    clear
    echo -e "${R}${BOLD}★ M7L TEAM TOOLS${W} ${C}| $1${W}"
    [ -n "$2" ] && echo -e "${Y}$2${W}"
    echo -e "${Y}Instagram:${W} ${C}m7l.misoz${W}   ${Y}Telegram:${W} ${C}m7lmisoz${W}"
    echo -e "${G}----------------------------------------------${W}"
    echo -e "${C}• Folder: ${M7L_OUT:-$PWD}${W}\n"
}

m7l_step() { echo -e "\n${Y}[M7L] $*${W}"; }
m7l_ok()   { echo -e "${G}✔ $*${W}"; }
m7l_err()  { echo -e "${R}✖ $*${W}"; }

# m7l_need <command> <installer...>   installs only when the command is missing
m7l_need() {
    local cmd="$1"; shift
    command -v "$cmd" >/dev/null 2>&1 && return 0
    m7l_step "Installing $cmd ..."
    "$@"
    hash -r
    if command -v "$cmd" >/dev/null 2>&1; then m7l_ok "$cmd ready"; M7L_INSTALLED=1; return 0; fi
    m7l_err "Could not install $cmd"; return 1
}

m7l_pkg() { pkg install -y "$@"; }
m7l_pip() {
    command -v python >/dev/null 2>&1 || pkg install -y python
    python -m pip install --disable-pip-version-check "$@" || python -m pip install --disable-pip-version-check --break-system-packages "$@"
}
m7l_go() {
    command -v go >/dev/null 2>&1 || pkg install -y golang
    go install "$@"
}
m7l_gem() { command -v gem >/dev/null 2>&1 || pkg install -y ruby; gem install "$@"; }
m7l_npm() { command -v npm >/dev/null 2>&1 || pkg install -y nodejs; npm install -g "$@"; }

# m7l_git <name> <url> [setup command run inside the repo]
m7l_git() {
    local name="$1" url="$2" setup="$3" dir="$M7L_SRC/$1"
    if [ ! -d "$dir/.git" ]; then
        command -v git >/dev/null 2>&1 || pkg install -y git
        m7l_step "Downloading $name ..."
        rm -rf "$dir"
        git clone --depth 1 "$url" "$dir" || { m7l_err "Clone failed"; return 1; }
        if [ -n "$setup" ]; then
            m7l_step "Setting up $name ..."
            (cd "$dir" && eval "$setup")
        fi
        M7L_INSTALLED=1
    fi
    return 0
}

# After installing, pause briefly and clean the screen so the tool starts clean
m7l_ready() {
    if [ -n "$M7L_INSTALLED" ]; then
        echo -e "\n${G}[M7L] ✔ Ready — starting...${W}"; sleep 2
    fi
    m7l_banner "$1" "$2"
}

m7l_ask() {  # m7l_ask "Prompt" -> $REPLY
    REPLY=""
    while [ -z "$REPLY" ]; do
        read -r -p "$(echo -e "${M}➜ $1: ${W}")" REPLY || exit 0
    done
}

# Interactive shell in the output folder with the tool ready to use
m7l_shell() {
    echo -e "$1"
    echo -e "\n${C}Type the commands above. Type ${Y}exit${C} to close.${W}\n"
    M7L_PS1='\[\e[1;31m\]M7L\[\e[0m\] \[\e[33m\]\w\[\e[0m\] \[\e[32m\]❯\[\e[0m\] '
    bash --rcfile <(echo "source ~/.bashrc 2>/dev/null; PS1='$M7L_PS1'") -i
}
