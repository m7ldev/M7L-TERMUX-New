# M7L TEAM - auto install missing commands for shell tools.
# Sourced before running a .sh tool; exported so child bash scripts inherit it.
command_not_found_handle() {
    local cmd="$1"
    local pkgname=""
    local cnf="$PREFIX/libexec/termux/command-not-found"

    # Ask Termux which package provides this command
    if [ -x "$cnf" ]; then
        pkgname=$("$cnf" "$cmd" 2>&1 | grep -oE 'pkg install [A-Za-z0-9.+_-]+' | head -n1 | awk '{print $3}')
    fi
    [ -z "$pkgname" ] && pkgname="$cmd"

    # Avoid loops on the same command
    case " $M7L_TRIED " in *" $cmd "*)
        echo -e "\e[31m[M7L] Command not found: $cmd\e[0m" >&2; return 127 ;;
    esac
    export M7L_TRIED="$M7L_TRIED $cmd"

    echo -e "\e[33m[M7L] '$cmd' is missing -> installing package: $pkgname\e[0m" >&2
    if pkg install -y "$pkgname" >&2 && hash -r && command -v "$cmd" >/dev/null 2>&1; then
        echo -e "\e[32m[M7L] ✔ Installed $pkgname\e[0m\n" >&2
        "$@"
        return $?
    fi
    echo -e "\e[31m[M7L] Could not install '$cmd'\e[0m" >&2
    return 127
}
export -f command_not_found_handle
