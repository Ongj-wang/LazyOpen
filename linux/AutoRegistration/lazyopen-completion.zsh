#compdef lazyopen lazyopen.exe

_lazyopen_complete() {
  local -a names exact_names
  local script_dir="${${(%):-%N}:h}"
  local list_file="${LAZYOPEN_LIST_FILE:-$(cd -- "$script_dir/.." && pwd)/lazylist.txt}"

  if [[ "$words[CURRENT-1]" == "-open" || "$words[CURRENT-1]" == "-o" || "$words[CURRENT-1]" == "-folder" || "$words[CURRENT-1]" == "-f" || "$words[CURRENT-1]" == "-del" || "$words[CURRENT-1]" == "-terminal" || "$words[CURRENT-1]" == "-teminal" || "$words[CURRENT-1]" == "-t" ]]; then
    if [[ "$PREFIX" == *.* ]]; then
      local project_root="${list_file:h}"
      local -a subdir_names
      local line
      for line in "${(@f)$("${PYTHON_BIN:-python3}" "$project_root/main.py" -complete "$PREFIX" 2>/dev/null)}"; do
        [[ -n "$line" ]] && subdir_names+=("$line")
      done
      compadd -a subdir_names
      return
    fi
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
