# Building source — shared helpers (sourced by build.sh and libs.sh)
# Markers read by the app:  @@STAGE <percent> <text>   @@APK <path>   @@ERROR <text>   @@OK <text>

export DEBIAN_FRONTEND=noninteractive
export SDK="$HOME/android-sdk"
export ANDROID_HOME="$SDK" ANDROID_SDK_ROOT="$SDK"
export TMPDIR="${TMPDIR:-$PREFIX/tmp}"
mkdir -p "$TMPDIR" "$SDK"

CMDLINE_URL="https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip"
NDK_API="https://api.github.com/repos/lzhiyong/termux-ndk/releases/latest"

stage() { echo "@@STAGE $1 $2"; }
die()   { echo "@@ERROR $*"; exit 1; }
ok()    { echo "@@OK $*"; }

APT_DONE=0
apt_update() {
    [ "$APT_DONE" = 1 ] && return 0
    echo "› apt update"
    apt-get update -y 2>&1 && APT_DONE=1
}
pkg_has() { dpkg -s "$1" >/dev/null 2>&1; }
pkg_get() {
    for p in "$@"; do
        pkg_has "$p" && continue
        apt_update
        echo "› installing $p"
        apt-get install -y -o Dpkg::Options::=--force-confnew "$p" 2>&1 || return 1
        # remember what this tool installed, so “clean up” removes only that
        mkdir -p "$HOME/.bsource"; echo "$p" >> "$HOME/.bsource/installed-pkgs"
    done
}
pkg_del() { for p in "$@"; do pkg_has "$p" && apt-get remove -y "$p" 2>&1; done; true; }

java_home() { echo "$PREFIX/lib/jvm/java-$1-openjdk"; }
any_java() {
    for v in 17 21; do [ -x "$(java_home $v)/bin/java" ] && { java_home $v; return 0; }; done
    return 1
}

ensure_aapt2() {
    [ -x "$PREFIX/bin/aapt2" ] && return 0
    pkg_get aapt 2>/dev/null
    [ -x "$PREFIX/bin/aapt2" ] && return 0
    pkg_get aapt2 2>/dev/null
    [ -x "$PREFIX/bin/aapt2" ]
}

ensure_cmdline() {
    [ -x "$SDK/cmdline-tools/latest/bin/sdkmanager" ] && return 0
    pkg_get curl unzip || return 1
    local t="$TMPDIR/bs_cmdline.zip"
    echo "› downloading Android command-line tools"
    curl -fL --retry 3 -o "$t" "$CMDLINE_URL" 2>&1 || return 1
    mkdir -p "$SDK/cmdline-tools"
    rm -rf "$SDK/cmdline-tools/latest" "$SDK/cmdline-tools/cmdline-tools"
    unzip -q -o "$t" -d "$SDK/cmdline-tools" || return 1
    mv "$SDK/cmdline-tools/cmdline-tools" "$SDK/cmdline-tools/latest"
    rm -f "$t"
    [ -x "$SDK/cmdline-tools/latest/bin/sdkmanager" ] || chmod +x "$SDK/cmdline-tools/latest/bin/"* 2>/dev/null
    [ -x "$SDK/cmdline-tools/latest/bin/sdkmanager" ]
}

sdkm() {
    local jh; jh="$(any_java)" || { echo "! Java is needed for sdkmanager"; return 1; }
    JAVA_HOME="$jh" bash "$SDK/cmdline-tools/latest/bin/sdkmanager" --sdk_root="$SDK" "$@" 2>&1 | grep -vE '^\[=*|^$' ; return ${PIPESTATUS[0]}
}

licenses() { mkdir -p "$SDK/licenses"; yes 2>/dev/null | sdkm --licenses >/dev/null 2>&1; true; }

# Google's build-tools are x86 programs: point them to the ARM versions from the package repo
fix_buildtools() {
    for d in "$SDK"/build-tools/*/; do
        [ -d "$d" ] || continue
        for b in aapt aapt2 zipalign; do [ -x "$PREFIX/bin/$b" ] && ln -sf "$PREFIX/bin/$b" "$d$b"; done
    done
}

ensure_platform() {
    [ -f "$SDK/platforms/android-$1/android.jar" ] && return 0
    ensure_cmdline || return 1
    licenses
    echo "› installing Android SDK platform $1"
    sdkm "platforms;android-$1"
    [ -f "$SDK/platforms/android-$1/android.jar" ]
}

ensure_buildtools() {
    local v="${1:-35.0.0}"
    if [ ! -d "$SDK/build-tools/$v" ]; then
        ensure_cmdline || return 1
        licenses
        echo "› installing build-tools $v"
        sdkm "build-tools;$v"
    fi
    fix_buildtools
    [ -d "$SDK/build-tools/$v" ]
}

# the real installed NDK (not one of the version aliases made by link_ndk)
ndk_dir() {
    for d in "$SDK"/ndk/*/; do
        d="${d%/}"
        [ -f "$d/source.properties" ] || continue
        [ -L "$d/toolchains" ] && continue
        echo "$d"; return 0
    done
    return 1
}

NDK_URL="https://github.com/lzhiyong/termux-ndk/releases/download/android-ndk/android-ndk-r29-aarch64.tar.xz"

ensure_ndk() {
    [ -n "$(ndk_dir)" ] && return 0
    case "$(uname -m)" in
        aarch64|arm64) ;;
        *) echo "! The NDK for phones exists only for 64-bit ARM (aarch64). This phone is $(uname -m)."; return 1 ;;
    esac
    pkg_get curl unzip tar xz-utils || return 1
    local url="$NDK_URL"
    # newer release? take its aarch64 archive (tar.xz / zip) from the GitHub API
    local api; api=$(curl -fsSL "$NDK_API" 2>/dev/null | grep -o '"browser_download_url": *"[^"]*"' | sed 's/.*"\(http[^"]*\)"$/\1/' \
                      | grep -iE 'aarch64|arm64' | grep -iE '\.(tar\.xz|tar\.gz|zip)$' | head -1)
    [ -n "$api" ] && url="$api"
    local t="$TMPDIR/bs_ndk.$(echo "$url" | grep -oE '(tar\.xz|tar\.gz|zip)$')" x="$TMPDIR/bs_ndk_x"
    echo "› downloading the NDK (~350 MB): $url"
    curl -fL --retry 3 -o "$t" "$url" 2>&1 | tail -n 2
    [ "${PIPESTATUS[0]}" = 0 ] && [ -s "$t" ] || { echo "! NDK download failed (check the internet)"; rm -f "$t"; return 1; }
    rm -rf "$x"; mkdir -p "$x"
    echo "› unpacking the NDK"
    case "$t" in
        *.zip) unzip -q -o "$t" -d "$x" ;;
        *) tar -xf "$t" -C "$x" ;;
    esac || { echo "! could not unpack the NDK"; rm -f "$t"; return 1; }
    rm -f "$t"
    local top; top=$(find "$x" -maxdepth 3 -name source.properties | head -1 | xargs -r dirname)
    [ -n "$top" ] || { echo "! unexpected NDK archive"; return 1; }
    local rev; rev=$(grep -i 'Pkg.Revision' "$top/source.properties" | sed 's/.*= *//' | tr -d ' \r')
    [ -n "$rev" ] || rev="r29"
    mkdir -p "$SDK/ndk"
    rm -rf "$SDK/ndk/$rev"
    mv "$top" "$SDK/ndk/$rev"
    rm -rf "$x"
    echo "› NDK $rev installed"
    [ -d "$SDK/ndk/$rev" ]
}

# the project asks for ndkVersion X → make $SDK/ndk/X point to the installed NDK
link_ndk() {
    local want="$1" have; have="$(ndk_dir)"
    [ -n "$want" ] && [ -n "$have" ] || return 0
    [ -e "$SDK/ndk/$want" ] && return 0
    # a folder of links to the installed NDK that reports the version the project wants
    mkdir -p "$SDK/ndk/$want"
    for e in "$have"/* "$have"/.[!.]*; do
        [ -e "$e" ] || continue
        [ "$(basename "$e")" = source.properties ] && continue
        ln -sfn "$e" "$SDK/ndk/$want/$(basename "$e")"
    done
    sed "s/^Pkg.Revision *=.*/Pkg.Revision = $want/" "$have/source.properties" > "$SDK/ndk/$want/source.properties"
    echo "› NDK $want → $(basename "$have")"
}

# ---------------------------------------------------------------- Gradle version that fits the project
# Android Gradle Plugin version used by the project (empty if unknown)
agp_version() {
    local v
    v=$(grep -rhoE --include='*.gradle' --include='*.kts' 'com\.android\.tools\.build:gradle:[0-9][0-9.]*' . 2>/dev/null | grep -oE '[0-9][0-9.]*$' | sort -V | tail -1)
    [ -z "$v" ] && v=$(grep -rhoE --include='*.gradle' --include='*.kts' 'com\.android\.(application|library)["'"'"')[:space:]]+version[[:space:]("'"'"']+[0-9][0-9.]*' . 2>/dev/null | grep -oE '[0-9][0-9.]*$' | sort -V | tail -1)
    [ -z "$v" ] && [ -f gradle/libs.versions.toml ] && v=$(grep -iE '^[[:space:]]*(agp|android[-_]?gradle[-_]?plugin|androidGradlePlugin|android-plugin|gradleplugin|androidGradle)[[:space:]]*=' gradle/libs.versions.toml | grep -oE '[0-9]+\.[0-9]+(\.[0-9]+)?' | head -1)
    echo "$v"
}

# Gradle version from gradle-wrapper.properties (empty if none)
wrapper_version() {
    [ -f gradle/wrapper/gradle-wrapper.properties ] || return 0
    grep -E '^distributionUrl' gradle/wrapper/gradle-wrapper.properties | grep -oE 'gradle-[0-9][0-9.]*(-rc-[0-9]+)?' | head -1 | sed 's/^gradle-//'
}

# Gradle version that works with a given AGP version
gradle_for_agp() {
    local a="$1" major minor
    major=$(echo "$a" | cut -d. -f1); minor=$(echo "$a" | cut -d. -f2)
    case "$major" in
        9) echo "9.2.1" ;;
        8) if [ "${minor:-0}" -ge 11 ] 2>/dev/null; then echo "8.14.3"; else echo "8.13"; fi ;;
        7) if [ "${minor:-0}" -ge 3 ] 2>/dev/null; then echo "7.6.4"; else echo "7.5.1"; fi ;;
        4|3) echo "6.9.4" ;;
        *) echo "8.13" ;;
    esac
}

# downloads (once) and prints the path of the gradle launcher for version $1
ensure_gradle_dist() {
    local v="$1" base="$HOME/.bsource/gradle"
    local g="$base/gradle-$v/bin/gradle"
    if [ ! -x "$g" ]; then
        pkg_get curl unzip >/dev/null || return 1
        mkdir -p "$base"
        local t="$TMPDIR/bs_gradle_$v.zip"
        echo "› downloading Gradle $v" >&2
        curl -fL --retry 3 -o "$t" "https://services.gradle.org/distributions/gradle-$v-bin.zip" >&2 || { rm -f "$t"; return 1; }
        rm -rf "$base/gradle-$v"
        unzip -q -o "$t" -d "$base" >&2 || { rm -f "$t"; return 1; }
        rm -f "$t"
        chmod +x "$g" 2>/dev/null
    fi
    [ -x "$g" ] && echo "$g"
}
