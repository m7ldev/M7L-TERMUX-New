# Building source — install / remove build components
# usage: libs.sh install|remove <component>...
#   java17 java21 gradle aapt2 cmdline platform-<N> buildtools ndk git required
. "$(dirname "$0")/common.sh"
. "$(dirname "$0")/ps.sh"
echo $$ > "$BS_PIDFILE"

action="$1"; shift
total=$#; i=0; fail=0
for c in "$@"; do
    i=$((i+1))
    stage $(( (i-1) * 100 / total )) "$c"
    case "$action:$c" in
        install:java17)     pkg_get openjdk-17 ;;
        install:java21)     pkg_get openjdk-21 ;;
        install:gradle)     pkg_get gradle ;;
        install:aapt2)      ensure_aapt2 && fix_buildtools ;;
        install:git)        pkg_get git ;;
        install:cmdline)    pkg_get openjdk-17 && ensure_cmdline && licenses ;;
        install:platform-*) pkg_get openjdk-17 && ensure_platform "${c#platform-}" ;;
        install:buildtools) pkg_get openjdk-17 && ensure_aapt2 && ensure_buildtools 35.0.0 ;;
        install:ndk)        ensure_ndk ;;
        install:ps5)        ensure_ps5 ;;
        install:ps4)        ensure_ps4 ;;
        install:ps3)        ensure_ps3 ;;
        install:ps2)        ensure_ps2 ;;
        install:ps1)        ensure_ps1 ;;
        remove:ps5)         rm -rf "$TC/ps5-payload-sdk" ;;
        remove:ps4)         rm -rf "$TC/OpenOrbis" "$SRC/create-fself" "$SRC/create-gp4" ;;
        remove:ps3)         rm -rf "$TC/ps3dev" "$SRC/ps3toolchain" ;;
        remove:ps2)         rm -rf "$TC/ps2dev" "$SRC/ps2dev" ;;
        remove:ps1)         rm -rf "$TC/mipsel-none-elf" "$TC/psn00bsdk" "$SRC/ps1" "$SRC/PSn00bSDK" ;;
        install:required)   pkg_get openjdk-17 unzip zip curl && ensure_aapt2 && ensure_cmdline && licenses \
                              && ensure_platform 34 && ensure_platform 35 && ensure_buildtools 35.0.0 ;;
        remove:java17)      pkg_del openjdk-17 ;;
        remove:java21)      pkg_del openjdk-21 ;;
        remove:gradle)      pkg_del gradle ;;
        remove:aapt2)       pkg_del aapt aapt2 ;;
        remove:git)         pkg_del git ;;
        remove:cmdline)     rm -rf "$SDK/cmdline-tools" ;;
        remove:platform-*)  rm -rf "$SDK/platforms/android-${c#platform-}" ;;
        remove:buildtools)  rm -rf "$SDK/build-tools" ;;
        remove:ndk)         rm -rf "$SDK/ndk" ;;
        remove:gradlecache) rm -rf "$HOME/.gradle/caches" "$HOME/.gradle/daemon" "$HOME/.gradle/wrapper/dists"; true ;;
        remove:projects)    rm -rf "$HOME/bsource-projects"; true ;;
        remove:toolchains)  rm -rf "$HOME/.bsource/toolchains"; true ;;
        remove:everything)  # free all space used by the tool (your APKs/ELFs in “Building source” are kept)
                            if [ "$BS_KEEP_PS" = 1 ]; then rm -rf "$TC/src" "$TC/bin"; else rm -rf "$HOME/.bsource/toolchains"; fi
                            rm -rf "$SDK" "$HOME/.gradle" "$HOME/.bsource/gradle" \
                                   "$HOME/bsource-projects" "$HOME/bsource-zips" "$HOME/.m2" "$HOME/go" "$HOME/.cache/go-build" "$TMPDIR"/bs_*
                            if [ -f "$HOME/.bsource/installed-pkgs" ]; then
                                # kept toolchains still need their runtime libraries
                                if [ "$BS_KEEP_PS" = 1 ]; then pk=$(sort -u "$HOME/.bsource/installed-pkgs" | grep -vE '^(lib|zlib|ncurses|openssl|gettext)' | tr '\n' ' ')
                                else pk=$(sort -u "$HOME/.bsource/installed-pkgs" | tr '\n' ' '); fi
                                [ -n "$pk" ] && apt-get remove -y $pk 2>&1 | tail -n 3
                                apt-get autoremove -y 2>&1 | tail -n 2; apt-get clean
                                rm -f "$HOME/.bsource/installed-pkgs"
                            fi
                            true ;;
        *) echo "! unknown: $action $c"; false ;;
    esac
    if [ $? = 0 ]; then echo "✓ $c"; else echo "✗ $c"; fail=$((fail+1)); fi
done
stage 100 "Done"
[ "$fail" = 0 ] || die "$fail item(s) failed — see the log"
ok "done"
