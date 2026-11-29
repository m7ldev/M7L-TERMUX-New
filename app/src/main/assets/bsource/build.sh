# Building source — build one Android Studio / Gradle project into an APK
# Input (environment):
#   BS_SRC      project folder or .zip          BS_NAME   project name (output folder)
#   BS_TYPE     debug | release                 BS_CLEAN  1 = clean first
#   BS_COPY     1 = build a private copy (fast, safe) / 0 = build in place
#   BS_MEM      Gradle memory in MB             BS_JAVA   17 | 21
#   BS_OFFLINE  1 = --offline                   BS_ARGS   extra Gradle arguments
#   BS_OUT      where the APKs are copied       BS_PIDFILE
. "$(dirname "$0")/common.sh"
echo $$ > "$BS_PIDFILE"

. "$(dirname "$0")/ps.sh"
stage 2 "Checking tools"
pkg_get unzip zip curl tar || die "Could not install unzip/curl (check the internet)"

stage 8 "Preparing the project"
WORK="$HOME/bsource-projects"
mkdir -p "$WORK"
if [ -f "$BS_SRC" ]; then
    dest="$WORK/$BS_NAME"
    rm -rf "$dest"; mkdir -p "$dest"
    echo "› unzipping $(basename "$BS_SRC")"
    unzip -q -o "$BS_SRC" -d "$dest" || die "Could not unzip the project"
elif [ "$BS_COPY" = 1 ]; then
    dest="$WORK/$BS_NAME"
    mkdir -p "$dest"
    echo "› copying project to the build folder"
    if command -v rsync >/dev/null 2>&1; then
        rsync -a --delete --exclude 'build/' --exclude '.gradle/' --exclude '.idea/' --exclude '.cxx/' "$BS_SRC/" "$dest/" || die "Copy failed"
    else
        rm -rf "$dest"; mkdir -p "$dest"
        (cd "$BS_SRC" && tar --exclude='./build' --exclude='*/build' --exclude='.gradle' --exclude='.idea' --exclude='.cxx' -cf - .) | (cd "$dest" && tar -xf -) || die "Copy failed"
    fi
else
    dest="$BS_SRC"
fi

TARGET="${BS_TARGET:-auto}"
[ "$TARGET" = auto ] && TARGET=$(detect_target "$dest")
echo "@@TARGET $TARGET"
echo "› target: $TARGET"
out="$BS_OUT/$BS_NAME"

if [ "$TARGET" != android ]; then
    root=$(root_with "$dest" Makefile makefile CMakeLists.txt meson.build configure)
    [ -n "$root" ] || die "No Makefile / CMakeLists.txt / meson.build in this project"
    cd "$root" || die "Cannot open $root"
    echo "› project: $root"
    [ "$BS_CLEAN" = 1 ] && { make clean >/dev/null 2>&1; rm -rf build; }
    marker="$TMPDIR/bs_marker_$$"; touch "$marker"; sleep 1
    "build_$TARGET"; rc=$?
    stage 98 "Collecting the files"
    collect_outputs "$marker" "$TARGET" "$out"
    n=$(cat "$TMPDIR/bs_count_$$" 2>/dev/null || echo 0); rm -f "$TMPDIR/bs_count_$$" "$marker"
    [ "$rc" = 0 ] || die "Build failed (exit $rc) — see the log"
    [ "$n" -gt 0 ] || die "Build finished but no output file (ELF/PKG/EXE) was found"
    stage 100 "Done"
    ok "$n file(s) in $out"
    exit 0
fi

# ---------------------------------------------------------------- Android (Gradle)
pkg_get "openjdk-$BS_JAVA" || die "Could not install Java $BS_JAVA (check the internet)"
ensure_aapt2 || die "Could not install aapt2"
export JAVA_HOME="$(java_home "$BS_JAVA")"
export PATH="$JAVA_HOME/bin:$PATH"
export GRADLE_OPTS="-Dorg.gradle.native=false -Dorg.gradle.vfs.watch=false"
java -version 2>&1 | head -1

# project root = the shallowest folder with settings.gradle(.kts), else build.gradle(.kts)
root=$(find "$dest" -maxdepth 5 \( -name settings.gradle -o -name settings.gradle.kts \) -not -path '*/build/*' 2>/dev/null | awk '{ print gsub("/","/"), $0 }' | sort -n | head -1 | cut -d' ' -f2-)
[ -z "$root" ] && root=$(find "$dest" -maxdepth 5 \( -name build.gradle -o -name build.gradle.kts \) -not -path '*/build/*' 2>/dev/null | awk '{ print gsub("/","/"), $0 }' | sort -n | head -1 | cut -d' ' -f2-)
[ -n "$root" ] || die "No Android project here (settings.gradle / build.gradle not found)"
root=$(dirname "$root")
cd "$root" || die "Cannot open $root"
echo "› project: $root"

stage 14 "Android SDK"
api=$(grep -rhoE --include='*.gradle' --include='*.kts' --include='gradle.properties' --include='*.toml' \
      'compileSdk(Version)?[[:space:]]*[=:(]?[[:space:]]*"?(android-)?[0-9]{2}' . 2>/dev/null | grep -oE '[0-9]{2}$' | sort -n | tail -1)
api="${api:-34}"
echo "› compileSdk $api"
ensure_platform "$api" || echo "! platform $api: Gradle will try to download it"
ensure_buildtools 35.0.0 || echo "! build-tools: Gradle will try to download them"
licenses

if grep -rqE --include='*.gradle' --include='*.kts' 'externalNativeBuild|ndkVersion|ndkBuild|cmake[[:space:]]*\{' . 2>/dev/null; then
    stage 17 "NDK (C/C++)"
    ensure_ndk || die "This project has C/C++ code and needs the NDK (Libraries → NDK). Its download failed."
    want=$(grep -rhoE --include='*.gradle' --include='*.kts' --include='gradle.properties' 'ndkVersion[[:space:]]*[=:]?[[:space:]]*"?[0-9]+\.[0-9]+\.[0-9]+' . 2>/dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)
    link_ndk "$want"
    for v in $(grep -rhoE --include='gradle.properties' '^ndkVersion=[0-9.]+' . 2>/dev/null | cut -d= -f2); do link_ndk "$v"; done
fi
fix_buildtools

# sdk.dir for this project
if [ -f local.properties ]; then sed -i '/^sdk.dir=/d' local.properties; fi
echo "sdk.dir=$SDK" >> local.properties

stage 20 "Gradle"
agp=$(agp_version)
[ -n "$agp" ] && echo "› Android Gradle Plugin $agp"
if [ -f gradlew ] && [ -f gradle/wrapper/gradle-wrapper.jar ]; then
    chmod +x gradlew 2>/dev/null
    G="bash ./gradlew"
    echo "› using the project's Gradle wrapper ($(wrapper_version))"
else
    # no wrapper: use the version from gradle-wrapper.properties, else the one that fits the AGP version
    gv="$BS_GRADLE"
    [ -z "$gv" ] || [ "$gv" = auto ] && gv=$(wrapper_version)
    [ -z "$gv" ] && gv=$(gradle_for_agp "$agp")
    echo "› no gradlew in the project → Gradle $gv"
    G=$(ensure_gradle_dist "$gv") || die "Could not download Gradle $gv (check the internet)"
    G="bash $G"
fi
if [ "$BS_TYPE" = release ]; then task="assembleRelease"; else task="assembleDebug"; fi
[ "$BS_CLEAN" = 1 ] && task="clean $task"
args="--no-daemon --console=plain --stacktrace --no-watch-fs -Pandroid.aapt2FromMavenOverride=$PREFIX/bin/aapt2"
args="$args -Dorg.gradle.jvmargs=-Xmx${BS_MEM}m -Dorg.gradle.workers.max=2 -Dfile.encoding=UTF-8"
[ "$BS_OFFLINE" = 1 ] && args="$args --offline"
marker="$TMPDIR/bs_marker_$$"
touch "$marker"
sleep 1
echo "› $G $task $BS_ARGS"
# shellcheck disable=SC2086
glog="$TMPDIR/bs_gradle_$$.log"
$G $task $args $BS_ARGS 2>&1 | tee "$glog"
rc=${PIPESTATUS[0]}
# offline mode but the libraries were never downloaded → try again online
if [ "$rc" != 0 ] && grep -q "available for offline mode" "$glog"; then
    echo "› offline mode has no downloaded libraries yet → retrying online"
    args="${args/ --offline/} -Porg.gradle.offline=false"
    # shellcheck disable=SC2086
    $G $task $args $BS_ARGS 2>&1
    rc=$?
fi
rm -f "$glog"
echo "@@GRADLE_EXIT $rc"

stage 98 "Collecting the APK"
n=0
while IFS= read -r f; do
    mkdir -p "$out"
    cp -f "$f" "$out/" && { echo "@@APK $out/$(basename "$f")"; n=$((n+1)); }
done < <(find . -path '*/build/outputs/*' \( -name '*.apk' -o -name '*.aab' \) -newer "$marker" 2>/dev/null)
rm -f "$marker"
[ "$rc" = 0 ] || die "Gradle failed (exit $rc) — see the log"
[ "$n" -gt 0 ] || die "Build finished but no APK was produced"
stage 100 "Done"
ok "$n file(s) in $out"
