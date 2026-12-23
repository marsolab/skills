#!/usr/bin/env bash
set -euo pipefail
die() { echo "$*" >&2; exit 2; }
force=false
hook=false
replace_hook=false
profile=standard
target=
for arg in "$@"; do
    case "$arg" in
        --force) force=true ;;
        --hook) hook=true ;;
        --force-hook) replace_hook=true ;;
        --profile=standard|--profile=strict) profile=${arg#*=} ;;
        -h|--help)
            echo "Usage: setup_golangci_lint.sh [module] [--profile=standard|strict] [--force] [--hook [--force-hook]]"
            exit 0 ;;
        -*) die "Unsupported option: $arg" ;;
        *) [[ -z "$target" ]] || die "Specify one module"; target=$arg ;;
    esac
done
if "$replace_hook" && ! "$hook"; then die "--force-hook requires --hook"; fi
root=$(cd "${target:-.}" && pwd -P)
[[ -f "$root/go.mod" ]] || die "Expected a module directory containing go.mod"
source_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../assets/lint" && pwd)
source_file="$source_dir/$profile.yml"
[[ -f "$source_file" ]] || die "Missing profile $profile"
config="$root/.golangci.yml"
for path in "$root"/.golangci.{yml,yaml,toml,json}; do
    [[ ! -L "$path" ]] || die "Refusing to replace symlink $path"
    if [[ -e "$path" ]]; then
        "$force" || die "Existing configuration preserved: $path"
        [[ -f "$path" && "$path" == "$config" ]] || die "Resolve alternate configuration explicitly: $path"
    fi
done
if "$hook"; then
    repo=$(git -C "$root" rev-parse --show-toplevel)
    hook_dir=$(git -C "$repo" rev-parse --git-path hooks)
    if [[ "$hook_dir" != /* ]]; then hook_dir="$repo/$hook_dir"; fi
    destination="$hook_dir/pre-commit"
    [[ ! -L "$destination" ]] || die "Refusing to replace a hook symlink"
    if [[ -e "$destination" ]]; then
        if ! "$replace_hook" || [[ ! -f "$destination" ]]; then
            die "Existing hook preserved"
        fi
    fi
    relative=$(git -C "$root" rev-parse --show-prefix)
fi
if command -v golangci-lint >/dev/null; then
    golangci-lint config verify --config "$source_file"
fi
temp_config=$(mktemp "$root/.golangci.XXXXXX")
temp_hook=
cleanup() {
    if [[ -f "$temp_config" ]]; then rm "$temp_config"; fi
    if [[ -n "$temp_hook" && -f "$temp_hook" ]]; then rm "$temp_hook"; fi
}
trap cleanup EXIT
cat "$source_file" > "$temp_config"
if "$hook"; then
    mkdir -p "$hook_dir"
    temp_hook=$(mktemp "$hook_dir/pre-commit.XXXXXX")
    {
        printf '%s\n' '#!/usr/bin/env bash' 'set -euo pipefail'
        printf 'cd -- %q\n' "./$relative"
        echo 'exec golangci-lint run --config=.golangci.yml ./...'
    } > "$temp_hook"
    chmod +x "$temp_hook"
fi
mv "$temp_config" "$config"
printf 'Installed %s at %s\n' "$profile" "$config"
if "$hook"; then
    mv "$temp_hook" "$destination"
    printf 'Installed hook at %s\n' "$destination"
fi
