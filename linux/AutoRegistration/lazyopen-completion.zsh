#compdef lazyopen lazyopen.exe

_lazyopen_complete() {
  local -a names exact_names
  local script_dir="${${(%):-%N}:h}"
  local list_file="${LAZYOPEN_LIST_FILE:-$(cd -- "$script_dir/.." && pwd)/lazylist.txt}"

  if [[ "$words[CURRENT-1]" == "-open" || "$words[CURRENT-1]" == "-o" || "$words[CURRENT-1]" == "-folder" || "$words[CURRENT-1]" == "-f" || "$words[CURRENT-1]" == "-del" || "$words[CURRENT-1]" == "-terminal" || "$words[CURRENT-1]" == "-teminal" || "$words[CURRENT-1]" == "-t" ]]; then
    if [[ -f "$list_file" ]]; then
      while IFS='|' read -r name _; do
        if [[ -n "$name" ]]; then
          if [[ "$name" == "$PREFIX" && -z "$SUFFIX" ]]; then
            exact_names+=("$name")
          else
            names+=("$name")
          fi
        fi
      done < "$list_file"
    fi
    names+=("${exact_names[@]}")
    compadd -a names
  else
    compadd -a - "-open" "-o" "-folder" "-f" "-del" "-terminal" "-teminal" "-t" "-list" "-add"
  fi
}

zstyle ':completion:*:complete:lazyopen:*' menu select
compdef _lazyopen_complete lazyopen lazyopen.exe
