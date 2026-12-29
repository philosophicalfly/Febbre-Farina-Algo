#!/bin/sh
# Builds the native part of the generator for every platform into bin/. Needs uv (https://docs.astral.sh/uv), which
# fetches the Zig compiler: one compiler for all of them.      ./build.sh [target ...]
set -e
cd "$(dirname "$0")"
mkdir -p bin

compile() { # zig's name of the target, options, file
	uv run -q --no-project --python 3.11 --with ziglang==0.13.0 python -m ziglang cc -target $1 -O2 -ffp-contract=off -g0 -s -w -shared \
		-DLIBDEFLATE_ASSEMBLER_DOES_NOT_SUPPORT_SHA3 -o $2 search.c mesh.c -Ilibdeflate libdeflate/lib/*.c libdeflate/lib/arm/*.c libdeflate/lib/x86/*.c
}

for target in ${*:-macos-aarch64 macos-x86_64 linux-x86_64 linux-aarch64 windows-x86_64 windows-aarch64}; do
	machine=${target#*-}
	case $target in
		macos-*) compile $machine-macos bin/$target.dylib ;;
		linux-*) compile "$machine-linux-gnu.2.17 -fPIC" bin/$target.so ;;
		windows-*) compile $machine-windows-gnu bin/$target.dll ;;
	esac
	echo $target
done
rm -f bin/*.lib bin/*.pdb
