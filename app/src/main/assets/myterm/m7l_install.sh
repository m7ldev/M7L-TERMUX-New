# M7L TEAM - installer with the same progress panel as the app, drawn inside the terminal.
#   m7l_many pkg1 pkg2 ...   install many (pkg -> python-NAME -> pip)
#   m7l_one  NAME            install one
# Used by Settings -> "Download basic tools" and by "pkg install" in M7L terminal pages.

M7L_DPKG="-o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confnew -o Dpkg::Options::=--force-confdef"
export DEBIAN_FRONTEND=noninteractive
export LANG="${LANG:-en_US.UTF-8}"
M7L_TOTAL_TXT=""

# big digits (3 rows, every glyph exactly 3 columns)
_m7l_big() { # text row
  local s="$1" r="$2" out="" c k
  local -A F0=([0]="█▀█" [1]="▀█ " [2]="▀▀█" [3]="▀▀█" [4]="█ █" [5]="█▀▀" [6]="█▀▀" [7]="▀▀█" [8]="█▀█" [9]="█▀█" [%]="▀ █")
  local -A F1=([0]="█ █" [1]=" █ " [2]="█▀▀" [3]=" ▀█" [4]="▀▀█" [5]="▀▀█" [6]="█▀█" [7]="  █" [8]="█▀█" [9]="▀▀█" [%]=" █ ")
  local -A F2=([0]="▀▀▀" [1]="▀▀▀" [2]="▀▀▀" [3]="▀▀▀" [4]="  ▀" [5]="▀▀▀" [6]="▀▀▀" [7]="  ▀" [8]="▀▀▀" [9]="▀▀▀" [%]="█ ▄")
  for ((k = 0; k < ${#s}; k++)); do
    c="${s:k:1}"
    case $r in 0) out+="${F0[$c]} ";; 1) out+="${F1[$c]} ";; 2) out+="${F2[$c]} ";; esac
  done
  printf '%s' "${out% }"
}

# terminal width; the panel never touches the last column (avoids auto-wrap)
_m7l_cols() { local c; c=$(stty size 2>/dev/null </dev/tty | cut -d' ' -f2); [ -z "$c" ] && c=$(tput cols 2>/dev/null); [ -z "$c" ] && c=${COLUMNS:-50}; c=$((c - 1)); [ "$c" -gt 60 ] && c=60; [ "$c" -lt 30 ] && c=30; echo "$c"; }

# one panel row: left border, text (already cut), right border at column W
_m7l_row() { # color-border text-with-colors
  printf '\033[2K%b│\033[0m %b\033[0m\033[%dG%b│\033[0m\n' "$1" "$2" "$M7L_W" "$1"
}

_m7l_cut() { local s="$1" n="$2"; s=${s//$'\r'/}; s=${s//$'\t'/ }; printf '%s' "${s:0:$n}"; }

# draw the panel at the top of the screen (same layout as the app's progress card)
#   $1 title  $2 percent  $3 state(run|ok|fail)  $4 message  $5 log file
m7l_panel() {
  local title="$1" pct=${2%%.*} state="$3" msg="$4" log="$5"
  [ -z "$pct" ] && pct=0; [ "$pct" -gt 100 ] && pct=100
  # the app draws the same card as its own progress panel on top of the terminal
  printf '%s\t%s\t%s\t%s\t%s\n' "$state" "$pct" "$title${M7L_COUNT:+   ($M7L_COUNT)}" "${msg//$'\t'/ }" "$log" > "$HOME/.m7l/progress.tmp" 2>/dev/null &&
    mv -f "$HOME/.m7l/progress.tmp" "$HOME/.m7l/progress" 2>/dev/null
  if [ "$M7L_GUI" = 1 ]; then
    if [ "$state" = run ]; then
      [ "$M7L_LAST_TITLE" != "$title" ] && { printf '\033[?25h\033[1;36m⬇ %s\033[0m\n' "$title"; M7L_LAST_TITLE="$title"; }
    else
      [ "$state" = ok ] && printf '\033[32m✔ %s\033[0m\n' "$title" || { printf '\033[31m✖ %s\033[0m\n' "$title"; tail -n 6 "$log" 2>/dev/null; }
      M7L_LAST_TITLE=""
      [ -n "$M7L_TOTAL_TXT" ] && printf '\033[90m  %s\033[0m\n' "$M7L_TOTAL_TXT"
    fi
    return 0
  fi
  local W; W=$(_m7l_cols); M7L_W=$W; local IW=$((W - 3))
  local B="\033[38;2;229;57;69m" PC="\033[1;38;2;34;227;210m" D="\033[38;2;55;65;81m"
  [ "$state" = ok ] && B="\033[38;2;34;197;94m" && PC="\033[1;38;2;34;197;94m"
  [ "$state" = fail ] && PC="\033[1;38;2;229;57;69m"
  local hr; hr=$(printf '%*s' $((W - 2)) '' | tr ' ' '-'); hr=${hr//-/─}
  local big="$pct" bw i txt left
  bw=$(( ${#big} * 4 ))            # digits + the small % sign
  left=$((IW - bw - 2)); [ $left -lt 4 ] && left=4
  printf '\033[?25l\033[H'
  printf '\033[2K%b╭%s╮\033[0m\n' "$B" "$hr"
  _m7l_row "$B" ""
  for i in 0 1 2; do
    case $i in
      0) txt="\033[1;97m$(_m7l_cut "$title" $left)";;
      1) txt="\033[38;2;139;150;170m$(_m7l_cut "M7L TEAM" $left)";;
      2) txt="";;
    esac
    local pc="%"; [ $i -ne 2 ] && pc=" "
    txt="$txt\033[$((W - bw - 1))G$PC$(_m7l_big "$big" $i)$pc"
    _m7l_row "$B" "$txt"
  done
  _m7l_row "$B" ""
  # gradient bar  #E53945 -> #8B5CF6 -> #22E3D2 (like the app)
  local cells=$((IW - 1)) f=$((pct * (IW - 1) / 100)) bar="" r g b h
  for ((i = 0; i < cells; i++)); do
    if [ $i -lt $f ]; then
      h=$((i * 200 / cells))
      if [ $h -lt 100 ]; then r=$((229 - 90 * h / 100)); g=$((57 + 35 * h / 100)); b=$((69 + 177 * h / 100))
      else h=$((h - 100)); r=$((139 - 105 * h / 100)); g=$((92 + 135 * h / 100)); b=$((246 - 36 * h / 100)); fi
      bar+="\033[38;2;${r};${g};${b}m█"
    else bar+="\033[38;2;38;45;58m█"; fi
  done
  _m7l_row "$B" "$bar"
  _m7l_row "$B" ""
  case $state in
    ok) _m7l_row "$B" "\033[32m$(_m7l_cut "✔ Completed successfully" $IW)";;
    fail) _m7l_row "$B" "\033[31m$(_m7l_cut "✖ Failed — check the log below" $IW)";;
    *) _m7l_row "$B" "\033[38;2;139;150;170m$(_m7l_cut "↓ $msg" $IW)";;
  esac
  # dark log box with its own rounded frame
  local LW=$((IW - 3)) lhr; lhr=$(printf '%*s' "$((IW - 1))" '' | tr ' ' '-'); lhr=${lhr//-/─}
  _m7l_row "$B" "$D╭${lhr:0:$((IW - 3))}╮"
  local n=0 line
  if [ -f "$log" ]; then
    while IFS= read -r line; do
      _m7l_row "$B" "$D│\033[38;2;74;222;128m $(_m7l_cut "$line" $((LW - 2)) | sed 's/\\/\\\\/g')\033[$((W - 2))G$D│"; n=$((n + 1))
    done < <(tail -n 8 "$log" 2>/dev/null | sed 's/\x1b\[[0-9;]*[A-Za-z]//g')
  fi
  while [ $n -lt 8 ]; do _m7l_row "$B" "$D│\033[$((W - 2))G│"; n=$((n + 1)); done
  _m7l_row "$B" "$D╰${lhr:0:$((IW - 3))}╯"
  [ -n "$M7L_TOTAL_TXT" ] && _m7l_row "$B" "\033[1;37m$(_m7l_cut "$M7L_TOTAL_TXT" $((IW - 1)))"
  printf '\033[2K%b╰%s╯\033[0m\n\033[J' "$B" "$hr"
}

# run a command in the background and animate the panel
#   $1 title  $2 mode(apt|other)  $3.. command
# another apt / dpkg already running (another tab, a tool installing ffmpeg ...)?
m7l_apt_busy() {
  local p c
  for p in /proc/[0-9]*; do
    [ "${p#/proc/}" = "$$" ] && continue
    c=$(tr '\0' ' ' <"$p/cmdline" 2>/dev/null) || continue
    case "$c" in apt\ *|apt-get\ *|*/apt\ *|*/apt-get\ *|dpkg\ *|*/dpkg\ *) return 0;; esac
  done
  return 1
}

# wait (up to 15 min) instead of failing with "Could not get lock"
m7l_wait_apt() {
  local n=0
  m7l_apt_busy || return 0
  printf '\033[33m⏳ Another install is running (other tab) – waiting for it to finish...\n   يوجد تثبيت ثاني شغال – ننتظره يخلص...\033[0m\n'
  while m7l_apt_busy && [ $n -lt 900 ]; do sleep 2; n=$((n + 2)); done
}

m7l_task() {
  local title="$1" mode="$2"; shift 2
  case "$1" in apt|apt-get) m7l_wait_apt;; esac
  local log="$HOME/.m7l/last_install.log" fifo="$HOME/.m7l/.status.$$" pid rc kind a p msg="starting…" pct=0 shown=0 t=0
  mkdir -p "$HOME/.m7l"; : >"$log"; rm -f "$fifo"; mkfifo "$fifo"
  if [ "$mode" = apt ]; then "$@" -o APT::Status-Fd=3 >"$log" 2>&1 3>"$fifo" &
  else "$@" >"$log" 2>&1 3>"$fifo" & fi
  pid=$!
  exec 4<"$fifo"
  while :; do
    if IFS=: read -r -t 0.25 -u 4 kind a p msg; then
      p=${p%%.*}
      case "$kind" in
        dlstatus) [ -n "$p" ] && pct=$((p / 2));;
        pmstatus) [ -n "$p" ] && pct=$((50 + p / 2));;
      esac
    else
      kill -0 $pid 2>/dev/null || break
      [ "$mode" != apt ] && [ $pct -lt 90 ] && pct=$((pct + (90 - pct) / 25 + 1))
      [ "$mode" != apt ] && msg=$(tail -n 1 "$log" 2>/dev/null | cut -c1-60)
    fi
    [ $shown -lt $pct ] && shown=$(( shown + (pct - shown + 2) / 3 ))
    m7l_panel "$title" "$shown" run "$msg" "$log"
  done
  exec 4<&-
  wait $pid; rc=$?
  rm -f "$fifo"
  if [ $rc -eq 0 ]; then m7l_panel "$title" 100 ok "done" "$log"; else m7l_panel "$title" "$shown" fail "error" "$log"; fi
  printf '\033[?25h'
  return $rc
}

m7l_quiet_update() { m7l_task "Updating package lists" other apt-get update; }

# Termux needs an up-to-date system before new packages work (else: "dynamic library linking" / "error processing package")
m7l_repair() {
  dpkg --force-confnew --force-confdef --configure -a >/dev/null 2>&1
  m7l_task "Upgrading system packages (fix)" apt apt-get $M7L_DPKG -y --fix-broken full-upgrade
  dpkg --force-confnew --force-confdef --configure -a >/dev/null 2>&1
  return 0
}

m7l_need_upgrade() { apt-get -s -o Debug::NoLocking=1 full-upgrade 2>/dev/null | grep -q '^Inst '; }

m7l_apt_install() { m7l_task "Installing: $1" apt apt-get $M7L_DPKG -y "${@:2}" install "$1"; }

# apt install + automatic repair: refresh lists, then switch to the official mirror
m7l_apt_fix() {
  m7l_apt_install "$1" && return 0
  if grep -qiE 'error processing|dynamic-library|linking|half-configured|dpkg was interrupted|unmet dependencies|broken packages' "$HOME/.m7l/last_install.log" 2>/dev/null; then
    m7l_repair; m7l_apt_install "$1" && return 0
  fi
  sleep 1; m7l_quiet_update
  m7l_apt_install "$1" --fix-missing && return 0
  echo 'deb https://packages-cf.termux.dev/apt/termux-main stable main' > "$PREFIX/etc/apt/sources.list"
  rm -f "$PREFIX/etc/termux/chosen_mirrors" 2>/dev/null
  m7l_task "Switching to the official mirror" other apt-get update
  m7l_apt_install "$1" --fix-missing
}

m7l_one() {
  local n="$1"
  if apt-cache show "$n" >/dev/null 2>&1; then m7l_apt_fix "$n"
  elif apt-cache show "python-$n" >/dev/null 2>&1; then m7l_apt_fix "python-$n"
  else
    command -v python >/dev/null 2>&1 || m7l_apt_fix python || return 1
    m7l_task "Installing: $n (pip)" other python -m pip install --disable-pip-version-check --progress-bar off "$n" ||
      m7l_task "Installing: $n (pip)" other python -m pip install --disable-pip-version-check --progress-bar off --break-system-packages "$n"
  fi
}

m7l_many() {
  local list=() x; for x in "$@"; do case "$x" in -*) ;; *) list+=("$x");; esac; done
  local total=${#list[@]} i=0 okl=() bad=() f
  [ $total -eq 0 ] && { echo "usage: pkg install NAME…"; return 1; }
  clear
  dpkg --force-confnew --force-confdef --configure -a >/dev/null 2>&1
  M7L_TOTAL_TXT="TOTAL  0 / $total"
  m7l_quiet_update
  if m7l_need_upgrade; then M7L_TOTAL_TXT="TOTAL  0 / $total  (upgrading system first)"; m7l_repair; fi
  for x in "${list[@]}"; do
    i=$((i + 1)); f=$((i * 20 / total)); M7L_COUNT="$i/$total"
    M7L_TOTAL_TXT="TOTAL [$i/$total] $(printf '%*s' "$f" '' | tr ' ' '#')$(printf '%*s' $((20 - f)) '' | tr ' ' '.') $((i * 100 / total))%  fail:${#bad[@]}"
    if m7l_one "$x"; then okl+=("$x"); else bad+=("$x"); sleep 2; fi
  done
  M7L_TOTAL_TXT=""; M7L_COUNT=""
  { echo "Installed: ${#okl[@]} / $total"; [ ${#bad[@]} -gt 0 ] && echo "Failed: ${bad[*]}"; echo "Log of the last step: ~/.m7l/last_install.log"; } >"$HOME/.m7l/summary.txt"
  if [ ${#bad[@]} -eq 0 ]; then m7l_panel "Done – ${#okl[@]} / $total installed" 100 ok "" "$HOME/.m7l/summary.txt"
  else m7l_panel "Done – ${#okl[@]} / $total installed" $(( ${#okl[@]} * 100 / total )) fail "" "$HOME/.m7l/summary.txt"; fi
  printf '\033[?25h'
  [ ${#bad[@]} -eq 0 ]
}
