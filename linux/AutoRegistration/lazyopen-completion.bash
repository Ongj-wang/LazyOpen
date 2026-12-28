_lazyopen_complete() {
  local cur prev cword
  _init_completion || return

  cur="${COMP_WORDS[COMP_CWORD]}"
  prev="${COMP_WORDS[COMP_CWORD-1]}"

  case "$prev" in
    -open|-o|-folder|-f|-del|-terminal|-teminal|-t)
      local list_file="${LAZYOPEN_LIST_FILE:-$(cd -- "$script_dir/.." && pwd)/lazylist.txt}"
      if [[ -f "$list_file" ]]; then
        local names=()
        local exact_names=()
        while IFS='|' read -r name _; do
          if [[ -n "$name" ]]; then
            if [[ "$name" == "$cur" ]]; then
              exact_names+=("$name")
            else
              names+=("$name")
            fi
          fi
        done < "$list_file"
        names+=("${exact_names[@]}")
        COMPREPLY=( $(compgen -W "${names[*]}" -- "$cur") )
      fi
      ;;
    *)
      COMPREPLY=( $(compgen -W "-open -o -folder -f -del -terminal -teminal -t -list -add -help" -- "$cur") )
      ;;
  esac
}

complete -F _lazyopen_complete lazyopen lazyopen.exe
