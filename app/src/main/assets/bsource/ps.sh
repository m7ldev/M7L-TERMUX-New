# Building source — PlayStation homebrew + plain C/C++ (Make / CMake / Meson) projects
# Sourced by build.sh after common.sh. Every SDK / toolchain is fetched the first time it is needed.

TC="$HOME/.bsource/toolchains"
SRC="$TC/src"
JOBS="$(nproc 2>/dev/null || echo 4)"
mkdir -p "$TC" "$SRC"

# ---------------------------------------------------------------- which kind of project is this?
detect_target() {
    local d="$1"
    g() { grep -rqsE --include='Makefile' --include='makefile' --include='*.mk' --include='CMakeLists.txt' --include='*.cmake' \
            --include='CMakePresets.json' --include='meson.build' --include='*.sh' "$1" "$d" 2>/dev/null; }
    if g 'PS5_PAYLOAD_SDK|prospero'; then echo ps5
    elif g 'OO_PS4_TOOLCHAIN|OpenOrbis|PS4_PAYLOAD_SDK'; then echo ps4
    elif g 'PSL1GHT|PS3DEV|ppu-gcc|ppu-lv2'; then echo ps3
    elif g 'PS2SDK|PS2DEV|mips64r5900el|ee-gcc'; then echo ps2
    elif g 'PSN00BSDK|PSn00bSDK|psn00bsdk|libpsn00b'; then echo ps1
    elif find "$d" -maxdepth 5 \( -name settings.gradle -o -name settings.gradle.kts -o -name build.gradle -o -name build.gradle.kts \) 2>/dev/null | grep -q .; then echo android
    else echo native
    fi
}

# shallowest folder containing one of the given file names
root_with() {
    local d="$1"; shift
    local expr=() first=1
    for n in "$@"; do [ $first = 1 ] && first=0 || expr+=(-o); expr+=(-name "$n"); done
    find "$d" -maxdepth 5 \( "${expr[@]}" \) -not -path '*/build/*' 2>/dev/null \
        | awk '{ print gsub("/","/"), $0 }' | sort -n | head -1 | cut -d' ' -f2- | xargs -r -d '\n' dirname
}

# clang-15 / clang-18 … names some SDKs ask for → Termux's clang
clang_shims() {
    mkdir -p "$TC/bin"
    for v in 13 14 15 16 17 18 19 20 21; do
        ln -sf "$PREFIX/bin/clang" "$TC/bin/clang-$v"
        ln -sf "$PREFIX/bin/clang++" "$TC/bin/clang++-$v"
        [ -x "$PREFIX/bin/ld.lld" ] && ln -sf "$PREFIX/bin/ld.lld" "$TC/bin/ld.lld-$v"
        [ -x "$PREFIX/bin/lld" ] && ln -sf "$PREFIX/bin/lld" "$TC/bin/lld-$v"
        for t in llvm-ar llvm-strip llvm-objcopy llvm-nm llvm-ranlib llvm-readelf llvm-objdump; do
            [ -x "$PREFIX/bin/$t" ] && ln -sf "$PREFIX/bin/$t" "$TC/bin/$t-$v"
        done
    done
    export PATH="$TC/bin:$PATH"
}

gh_asset() {   # gh_asset owner/repo regex  → first release asset url matching regex
    curl -fsSL "https://api.github.com/repos/$1/releases/latest" 2>/dev/null \
        | grep -o '"browser_download_url": *"[^"]*"' | sed 's/.*"\(http[^"]*\)"$/\1/' | grep -iE "$2" | head -1
}

fetch_extract() {   # fetch_extract url destdir
    local u="$1" d="$2" t="$TMPDIR/bs_dl_$$"
    echo "› downloading $u"
    curl -fL --retry 3 -o "$t" "$u" 2>&1 || { rm -f "$t"; return 1; }
    mkdir -p "$d"
    case "$u" in
        *.zip) unzip -q -o "$t" -d "$d" ;;
        *) tar -xf "$t" -C "$d" ;;
    esac
    local rc=$?
    rm -f "$t"
    return $rc
}

host_build_deps() {
    stage 6 "Installing compiler tools (first time only)"
    pkg_get build-essential git make cmake autoconf automake libtool bison flex texinfo patch wget \
            python pkg-config libgmp libmpfr libmpc zlib libelf ncurses openssl gettext 2>&1 | tail -n 40
}

# ---------------------------------------------------------------- PS5 (ps5-payload-dev SDK, clang + lld)
ensure_ps5() {
    stage 10 "PS5 payload SDK"
    pkg_get clang lld llvm make cmake pkg-config curl unzip || return 1
    clang_shims
    local d="$TC/ps5-payload-sdk"
    if [ ! -d "$d/toolchain" ] && [ ! -d "$d/target" ]; then
        rm -rf "$d" "$TC/_ps5"
        fetch_extract "https://github.com/ps5-payload-dev/sdk/releases/latest/download/ps5-payload-sdk.zip" "$TC/_ps5" || return 1
        local top; top=$(find "$TC/_ps5" -maxdepth 3 -type d \( -name toolchain -o -name target \) | head -1 | xargs -r dirname)
        [ -n "$top" ] || { echo "! unexpected PS5 SDK archive"; return 1; }
        mv "$top" "$d"; rm -rf "$TC/_ps5"
    fi
    export PS5_PAYLOAD_SDK="$d"
    echo "› PS5_PAYLOAD_SDK=$d"
}

build_ps5() {
    ensure_ps5 || die "Could not set up the PS5 payload SDK"
    stage 30 "Compiling for PS5"
    if [ -f CMakeLists.txt ] && [ -x "$PS5_PAYLOAD_SDK/bin/prospero-cmake" ]; then
        "$PS5_PAYLOAD_SDK/bin/prospero-cmake" -S . -B build 2>&1 && cmake --build build -j"$JOBS" 2>&1
    else
        make -j"$JOBS" PS5_PAYLOAD_SDK="$PS5_PAYLOAD_SDK" 2>&1
    fi
}

# ---------------------------------------------------------------- PS4 (OpenOrbis toolchain, clang + lld)
ensure_ps4() {
    stage 10 "OpenOrbis PS4 toolchain"
    pkg_get clang lld llvm make cmake git golang curl unzip || return 1
    clang_shims
    local d="$TC/OpenOrbis"
    if [ ! -d "$d/include" ]; then
        rm -rf "$d" "$TC/_oo"
        local u; u=$(gh_asset OpenOrbis/OpenOrbis-PS4-Toolchain 'linux.*\.(tar\.gz|zip)$')
        [ -z "$u" ] && u=$(gh_asset OpenOrbis/OpenOrbis-PS4-Toolchain '\.(tar\.gz|zip)$')
        [ -n "$u" ] || { echo "! OpenOrbis download link not found"; return 1; }
        fetch_extract "$u" "$TC/_oo" || return 1
        local top; top=$(find "$TC/_oo" -maxdepth 4 -type d -name include | while read -r i; do [ -d "$i/orbis" ] && dirname "$i"; done | head -1)
        [ -n "$top" ] || { echo "! unexpected OpenOrbis archive"; return 1; }
        mv "$top" "$d"; rm -rf "$TC/_oo"
    fi
    export OO_PS4_TOOLCHAIN="$d"
    mkdir -p "$d/bin/linux"
    # the release tools are x86 programs → rebuild the Go ones for ARM
    for tool in create-fself create-gp4; do
        [ -f "$d/bin/linux/.$tool-arm" ] && continue
        echo "› building $tool for ARM"
        rm -rf "$SRC/$tool"
        git clone --depth 1 "https://github.com/OpenOrbis/$tool" "$SRC/$tool" 2>&1 | tail -2
        ( cd "$SRC/$tool" && { go build -o "$d/bin/linux/$tool" . 2>&1 || go build -o "$d/bin/linux/$tool" ./cmd/$tool 2>&1 || \
            { m=$(find . -name main.go -not -path '*/vendor/*' | head -1); [ -n "$m" ] && go build -o "$d/bin/linux/$tool" "$(dirname "$m")" 2>&1; }; } ) \
            && touch "$d/bin/linux/.$tool-arm" || echo "! $tool could not be built"
    done
    # PKG: PkgTool needs .NET; works when the .dll is shipped and dotnet is available
    if [ -f "$d/bin/linux/PkgTool.Core.dll" ] && [ ! -f "$d/bin/linux/.pkgtool-arm" ]; then
        if command -v dotnet >/dev/null 2>&1 || pkg_get dotnet8.0 2>/dev/null || pkg_get dotnet-sdk-8.0 2>/dev/null; then
            mv -f "$d/bin/linux/PkgTool.Core" "$d/bin/linux/PkgTool.Core.x86" 2>/dev/null
            printf '#!%s/bin/bash\nexec dotnet "%s/bin/linux/PkgTool.Core.dll" "$@"\n' "$PREFIX" "$d" > "$d/bin/linux/PkgTool.Core"
            chmod +x "$d/bin/linux/PkgTool.Core" && touch "$d/bin/linux/.pkgtool-arm"
        else
            echo "! .NET is not available on this phone → the ELF/eboot.bin are built, the .pkg step may fail"
        fi
    fi
    chmod +x "$d"/bin/linux/* 2>/dev/null
    export PATH="$d/bin/linux:$PATH"
    echo "› OO_PS4_TOOLCHAIN=$d"
}

build_ps4() {
    ensure_ps4 || die "Could not set up the OpenOrbis PS4 toolchain"
    stage 30 "Compiling for PS4"
    if [ -f CMakeLists.txt ] && [ ! -f Makefile ]; then
        cmake -S . -B build -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ 2>&1 && cmake --build build -j"$JOBS" 2>&1
    else
        make -j"$JOBS" OO_PS4_TOOLCHAIN="$OO_PS4_TOOLCHAIN" 2>&1
    fi
}

# ---------------------------------------------------------------- PS3 (ps3toolchain + PSL1GHT, built from source)
ensure_ps3() {
    export PS3DEV="$TC/ps3dev" PSL1GHT="$TC/ps3dev"
    export PATH="$PS3DEV/bin:$PS3DEV/ppu/bin:$PS3DEV/spu/bin:$PATH"
    [ -x "$PS3DEV/ppu/bin/ppu-gcc" ] && [ -d "$PSL1GHT/ppu/include" ] && return 0
    host_build_deps
    stage 10 "Building the PS3 toolchain from source (first time: can take hours)"
    rm -rf "$SRC/ps3toolchain"
    git clone --depth 1 https://github.com/ps3dev/ps3toolchain "$SRC/ps3toolchain" 2>&1 | tail -2 || return 1
    ( cd "$SRC/ps3toolchain" && MAKEFLAGS="-j$JOBS" ./toolchain.sh 2>&1 )
    [ -x "$PS3DEV/ppu/bin/ppu-gcc" ]
}

build_ps3() {
    ensure_ps3 || die "The PS3 toolchain could not be built on this phone — see the log"
    stage 40 "Compiling for PS3"
    make -j"$JOBS" 2>&1 && { grep -qE '^pkg:' Makefile 2>/dev/null && make pkg 2>&1; true; }
}

# ---------------------------------------------------------------- PS2 (ps2dev, built from source)
ensure_ps2() {
    export PS2DEV="$TC/ps2dev" PS2SDK="$TC/ps2dev/ps2sdk" GSKIT="$TC/ps2dev/gsKit"
    export PATH="$PS2DEV/bin:$PS2DEV/ee/bin:$PS2DEV/iop/bin:$PS2DEV/dvp/bin:$PS2SDK/bin:$PATH"
    ls "$PS2DEV"/ee/bin/*-gcc >/dev/null 2>&1 && [ -d "$PS2SDK/ee/include" ] && return 0
    host_build_deps
    stage 10 "Building the PS2 toolchain from source (first time: can take hours)"
    rm -rf "$SRC/ps2dev"
    git clone --depth 1 https://github.com/ps2dev/ps2dev "$SRC/ps2dev" 2>&1 | tail -2 || return 1
    ( cd "$SRC/ps2dev" && MAKEFLAGS="-j$JOBS" ./build-all.sh 2>&1 )
    ls "$PS2DEV"/ee/bin/*-gcc >/dev/null 2>&1
}

build_ps2() {
    ensure_ps2 || die "The PS2 toolchain could not be built on this phone — see the log"
    stage 40 "Compiling for PS2"
    make -j"$JOBS" 2>&1
}

# ---------------------------------------------------------------- PS1 (mipsel GCC + PSn00bSDK, built from source)
PS1_BINUTILS=2.43.1
PS1_GCC=14.2.0
ensure_ps1() {
    local tcdir="$TC/mipsel-none-elf" sdk="$TC/psn00bsdk"
    export PATH="$tcdir/bin:$PATH" PSN00BSDK_TC="$tcdir" PSN00BSDK_LIBS="$sdk/lib/libpsn00b"
    [ -x "$tcdir/bin/mipsel-none-elf-gcc" ] && [ -d "$sdk/lib/libpsn00b" ] && return 0
    host_build_deps
    local b="$SRC/ps1"
    mkdir -p "$b"
    if [ ! -x "$tcdir/bin/mipsel-none-elf-gcc" ]; then
        stage 10 "Building the PS1 compiler from source (first time: can take hours)"
        ( cd "$b" && rm -rf binutils-* gcc-* build-* \
          && fetch_extract "https://ftpmirror.gnu.org/gnu/binutils/binutils-$PS1_BINUTILS.tar.xz" "$b" \
          && mkdir build-binutils && cd build-binutils \
          && ../binutils-$PS1_BINUTILS/configure --prefix="$tcdir" --target=mipsel-none-elf --disable-docs --disable-nls \
               --disable-werror --with-float=soft MAKEINFO=true 2>&1 \
          && make -j"$JOBS" MAKEINFO=true 2>&1 && make install-strip MAKEINFO=true 2>&1 ) || return 1
        ( cd "$b" && fetch_extract "https://ftpmirror.gnu.org/gnu/gcc/gcc-$PS1_GCC/gcc-$PS1_GCC.tar.xz" "$b" \
          && mkdir build-gcc && cd build-gcc \
          && ../gcc-$PS1_GCC/configure --prefix="$tcdir" --target=mipsel-none-elf --disable-docs --disable-nls \
               --disable-werror --disable-libada --disable-libssp --disable-libquadmath --disable-libstdc++-v3 \
               --with-float=soft --enable-languages=c,c++ --without-isl --without-headers --with-gnu-as --with-gnu-ld MAKEINFO=true 2>&1 \
          && make -j"$JOBS" MAKEINFO=true all-gcc all-target-libgcc 2>&1 \
          && make MAKEINFO=true install-strip-gcc install-strip-target-libgcc 2>&1 ) || return 1
    fi
    if [ ! -d "$sdk/lib/libpsn00b" ]; then
        stage 20 "Building PSn00bSDK"
        rm -rf "$SRC/PSn00bSDK"
        git clone --depth 1 --recursive https://github.com/Lameguy64/PSn00bSDK "$SRC/PSn00bSDK" 2>&1 | tail -2 || return 1
        ( cd "$SRC/PSn00bSDK" && cmake --preset default -DCMAKE_INSTALL_PREFIX="$sdk" -DPSN00BSDK_TC="$tcdir" 2>&1 \
          && cmake --build ./build -j"$JOBS" 2>&1 && cmake --install ./build 2>&1 ) || return 1
    fi
    [ -d "$sdk/lib/libpsn00b" ]
}

build_ps1() {
    ensure_ps1 || die "The PS1 toolchain could not be built on this phone — see the log"
    stage 40 "Compiling for PS1"
    if [ -f CMakePresets.json ]; then
        cmake --preset default 2>&1 && cmake --build ./build -j"$JOBS" 2>&1
    elif [ -f CMakeLists.txt ]; then
        cmake -S . -B build -DCMAKE_TOOLCHAIN_FILE="$PSN00BSDK_LIBS/cmake/sdk.cmake" 2>&1 && cmake --build build -j"$JOBS" 2>&1
    else
        make -j"$JOBS" 2>&1
    fi
}

# ---------------------------------------------------------------- plain C / C++ (runs on the phone)
build_native() {
    stage 10 "C / C++ tools"
    pkg_get clang make cmake pkg-config || die "Could not install the compiler"
    stage 30 "Compiling"
    if [ -f CMakeLists.txt ]; then
        cmake -S . -B build -DCMAKE_BUILD_TYPE=Release 2>&1 && cmake --build build -j"$JOBS" 2>&1
    elif [ -f meson.build ]; then
        pkg_get meson ninja || die "Could not install meson"
        meson setup build 2>&1 && ninja -C build 2>&1
    elif [ -f configure ]; then
        sh ./configure --prefix="$HOME/.local" 2>&1 && make -j"$JOBS" 2>&1
    elif [ -f Makefile ] || [ -f makefile ]; then
        make -j"$JOBS" 2>&1
    else
        die "No Makefile / CMakeLists.txt / meson.build found"
    fi
}

# ---------------------------------------------------------------- results
collect_outputs() {   # collect_outputs marker target outdir
    local marker="$1" target="$2" out="$3" n=0 pat
    case "$target" in
        ps1) pat='.*\.(exe|elf|bin|cue|iso)$' ;;
        ps2) pat='.*\.(elf|irx|iso)$' ;;
        ps3) pat='.*\.(elf|self|fake\.self|pkg|sprx|prx)$' ;;
        ps4) pat='.*\.(elf|oelf|bin|self|prx|sprx|pkg)$' ;;
        ps5) pat='.*\.(elf|bin|self|prx|sprx)$' ;;
        *)   pat='' ;;
    esac
    while IFS= read -r f; do
        case "$f" in *CMakeFiles*|*/.git/*|*.o|*.a) continue ;; esac
        if [ -z "$pat" ]; then
            # native: executables and shared libraries
            [ -x "$f" ] || case "$f" in *.so) ;; *) continue ;; esac
            case "$f" in *.sh|*.py|*.cmake|*/configure|*config.status) continue ;; esac
            head -c 4 "$f" 2>/dev/null | grep -q 'ELF' || continue
        fi
        mkdir -p "$out"
        cp -f "$f" "$out/" && { echo "@@APK $out/$(basename "$f")"; n=$((n+1)); }
    done < <(if [ -n "$pat" ]; then find . -type f -newer "$marker" -regextype posix-extended -iregex "$pat" 2>/dev/null;
             else find . -type f -newer "$marker" 2>/dev/null; fi)
    echo "$n" > "$TMPDIR/bs_count_$$"
}
