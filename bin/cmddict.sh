#!/usr/bin/env bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_FILE="$SCRIPT_DIR/../data/commands.json"

GREEN='\033[0;32m'; CYAN='\033[0;36m'; YELLOW='\033[1;33m'
RED='\033[0;31m'; BOLD='\033[1m'; RESET='\033[0m'

FZF_OPTS=(--height=40% --border=rounded --layout=reverse --color="bg:#1a1f0f,bg+:#2e3619,fg:#e8e0c8,fg+:#a8bc6e,prompt:#8a9a5b,pointer:#c9a84c,border:#3a4220")

check_deps() {
  if ! command -v jq &> /dev/null; then
    echo -e "${RED}Error: 'jq' is not installed. Run: sudo apt install jq${RESET}"
    exit 1
  fi
}

show_help() {
  echo -e "${BOLD}cmddict — Linux Command Dictionary${RESET}"
  echo ""
  echo -e "  ${CYAN}cmddict list${RESET}               List all commands"
  echo -e "  ${CYAN}cmddict search <keyword>${RESET}    Search by name, description or tag"
  echo -e "  ${CYAN}cmddict show <name>${RESET}         Show details of a command"
  echo -e "  ${CYAN}cmddict add${RESET}                 Add a new command"
  echo -e "  ${CYAN}cmddict edit${RESET}                Edit an existing command"
  echo -e "  ${CYAN}cmddict delete${RESET}              Delete a command"
  echo -e "  ${CYAN}cmddict fav <name>${RESET}          Toggle favorite"
  echo -e "  ${CYAN}cmddict favlist${RESET}             List favorite commands"
  echo -e "  ${CYAN}cmddict import <file>${RESET}       Import commands from JSON file"
  echo -e "  ${CYAN}cmddict help${RESET}                Show this help"
  echo ""
}

list_commands() {
  echo -e "${BOLD}All Commands:${RESET}"
  echo ""
  jq -r '.[] | "\(.name)|\(.category)|\(.description)"' "$DATA_FILE" | \
  while IFS='|' read -r name category desc; do
    printf "  ${GREEN}%-14s${RESET} ${YELLOW}[%-10s]${RESET} %s\n" "$name" "$category" "$desc"
  done
  echo ""
}

search_commands() {
  local keyword="$1"
  if [[ -z "$keyword" ]]; then
    echo -e "${RED}Usage: cmddict search <keyword>${RESET}"
    exit 1
  fi
  echo -e "${BOLD}Search results for '${keyword}':${RESET}"
  echo ""
  local results
  results=$(jq -r --arg kw "$keyword" \
    '.[] | select(
      (.name | ascii_downcase | contains($kw | ascii_downcase)) or
      (.description | ascii_downcase | contains($kw | ascii_downcase)) or
      (.tags[] | ascii_downcase | contains($kw | ascii_downcase))
    ) | "\(.name)|\(.category)|\(.description)"' "$DATA_FILE")
  if [[ -z "$results" ]]; then
    echo -e "  ${RED}No results found.${RESET}"
  else
    echo "$results" | while IFS='|' read -r name category desc; do
      printf "  ${GREEN}%-14s${RESET} ${YELLOW}[%-10s]${RESET} %s\n" "$name" "$category" "$desc"
    done
  fi
  echo ""
}

show_command() {
  local name="$1"
  if [[ -z "$name" ]]; then
    echo -e "${RED}Usage: cmddict show <name>${RESET}"
    exit 1
  fi
  local result
  result=$(jq -r --arg name "$name" '.[] | select(.name == $name)' "$DATA_FILE")
  if [[ -z "$result" ]]; then
    echo -e "${RED}Command '$name' not found.${RESET}"
    exit 1
  fi
  echo ""
  echo -e "  ${BOLD}${GREEN}$name${RESET}"
  echo -e "  ${BOLD}Description:${RESET} $(echo "$result" | jq -r '.description')"
  echo -e "  ${BOLD}Category:${RESET}    $(echo "$result" | jq -r '.category')"
  echo -e "  ${BOLD}Tags:${RESET}        $(echo "$result" | jq -r '.tags | join(", ")')"
  echo -e "  ${BOLD}Favorite:${RESET}    $(echo "$result" | jq -r '.favorite // false')"
  echo -e "  ${BOLD}Examples:${RESET}"
  echo "$result" | jq -r '.examples[]' | while read -r ex; do
    echo -e "    ${CYAN}$ $ex${RESET}"
  done
  echo ""
}

add_command() {
  echo -e "${BOLD}Add a new command:${RESET}"
  echo ""
  read -rp "  Name: " name
  read -rp "  Description: " description
  read -rp "  Category (file/search/network/process/permission/other): " category
  read -rp "  Tags (comma separated): " tags_input
  read -rp "  Example 1: " ex1
  read -rp "  Example 2 (optional): " ex2

  local tags_json
  tags_json=$(echo "$tags_input" | tr ',' '\n' | jq -R 'gsub("^ +| +$"; "")' | jq -s '.')
  local examples_json
  if [[ -n "$ex2" ]]; then
    examples_json=$(jq -n --arg e1 "$ex1" --arg e2 "$ex2" '[$e1, $e2]')
  else
    examples_json=$(jq -n --arg e1 "$ex1" '[$e1]')
  fi
  local next_id
  next_id=$(jq 'map(.id) | max + 1' "$DATA_FILE")
  local tmp
  tmp=$(mktemp)
  jq --arg name "$name" --arg desc "$description" --arg cat "$category" \
     --argjson tags "$tags_json" --argjson examples "$examples_json" \
     --argjson id "$next_id" \
     '. += [{id: $id, name: $name, description: $desc,
             category: $cat, tags: $tags, examples: $examples, favorite: false}]' \
     "$DATA_FILE" > "$tmp" && mv "$tmp" "$DATA_FILE"
  echo ""
  echo -e "${GREEN}✓ '$name' added successfully!${RESET}"
  echo ""
}

edit_command() {
  local name
  name=$(jq -r '.[].name' "$DATA_FILE" | fzf --prompt="edit > " "${FZF_OPTS[@]}")
  [[ -z "$name" ]] && return

  local cmd
  cmd=$(jq -r --arg name "$name" '.[] | select(.name == $name)' "$DATA_FILE")

  echo -e "${BOLD}Editing '$name' (press Enter to keep current value):${RESET}"
  echo ""

  local cur_desc cur_cat cur_tags cur_ex1 cur_ex2
  cur_desc=$(echo "$cmd" | jq -r '.description')
  cur_cat=$(echo "$cmd"  | jq -r '.category')
  cur_tags=$(echo "$cmd" | jq -r '.tags | join(", ")')
  cur_ex1=$(echo "$cmd"  | jq -r '.examples[0] // ""')
  cur_ex2=$(echo "$cmd"  | jq -r '.examples[1] // ""')

  read -rp "  Description [$cur_desc]: " new_desc
  read -rp "  Category    [$cur_cat]: "  new_cat
  read -rp "  Tags        [$cur_tags]: " new_tags
  read -rp "  Example 1   [$cur_ex1]: "  new_ex1
  read -rp "  Example 2   [$cur_ex2]: "  new_ex2

  new_desc=${new_desc:-$cur_desc}
  new_cat=${new_cat:-$cur_cat}
  new_tags=${new_tags:-$cur_tags}
  new_ex1=${new_ex1:-$cur_ex1}
  new_ex2=${new_ex2:-$cur_ex2}

  local tags_json
  tags_json=$(echo "$new_tags" | tr ',' '\n' | jq -R 'gsub("^ +| +$"; "")' | jq -s '.')
  local examples_json
  if [[ -n "$new_ex2" ]]; then
    examples_json=$(jq -n --arg e1 "$new_ex1" --arg e2 "$new_ex2" '[$e1, $e2]')
  else
    examples_json=$(jq -n --arg e1 "$new_ex1" '[$e1]')
  fi

  local tmp
  tmp=$(mktemp)
  jq --arg name "$name" --arg desc "$new_desc" --arg cat "$new_cat" \
     --argjson tags "$tags_json" --argjson examples "$examples_json" \
     'map(if .name == $name then
       .description = $desc | .category = $cat |
       .tags = $tags | .examples = $examples
     else . end)' "$DATA_FILE" > "$tmp" && mv "$tmp" "$DATA_FILE"

  echo ""
  echo -e "${GREEN}✓ '$name' updated successfully!${RESET}"
  echo ""
}

delete_command() {
  local name
  name=$(jq -r '.[].name' "$DATA_FILE" | fzf --prompt="delete > " "${FZF_OPTS[@]}")
  [[ -z "$name" ]] && return

  read -rp "  Delete '$name'? [y/N]: " confirm
  if [[ "$confirm" =~ ^[Yy]$ ]]; then
    local tmp
    tmp=$(mktemp)
    jq --arg name "$name" 'map(select(.name != $name))' \
      "$DATA_FILE" > "$tmp" && mv "$tmp" "$DATA_FILE"
    echo -e "${GREEN}✓ '$name' deleted.${RESET}"
  else
    echo -e "${YELLOW}Cancelled.${RESET}"
  fi
}

toggle_favorite() {
  local name="$1"
  if [[ -z "$name" ]]; then
    echo -e "${RED}Usage: cmddict fav <name>${RESET}"
    exit 1
  fi
  local exists
  exists=$(jq -r --arg name "$name" '.[] | select(.name == $name) | .name' "$DATA_FILE")
  if [[ -z "$exists" ]]; then
    echo -e "${RED}Command '$name' not found.${RESET}"
    exit 1
  fi
  local tmp
  tmp=$(mktemp)
  jq --arg name "$name" \
    'map(if .name == $name then .favorite = ((.favorite // false) | not) else . end)' \
    "$DATA_FILE" > "$tmp" && mv "$tmp" "$DATA_FILE"
  local new_val
  new_val=$(jq -r --arg name "$name" '.[] | select(.name == $name) | .favorite' "$DATA_FILE")
  echo -e "${GREEN}✓ '$name' favorite set to: $new_val${RESET}"
}

list_favorites() {
  echo -e "${BOLD}Favorite Commands:${RESET}"
  echo ""
  local results
  results=$(jq -r '.[] | select(.favorite == true) | "\(.name)|\(.category)|\(.description)"' "$DATA_FILE")
  if [[ -z "$results" ]]; then
    echo -e "  ${YELLOW}No favorites yet. Use: cmddict fav <name>${RESET}"
  else
    echo "$results" | while IFS='|' read -r name category desc; do
      printf "  ${GREEN}%-14s${RESET} ${YELLOW}[%-10s]${RESET} %s\n" "$name" "$category" "$desc"
    done
  fi
  echo ""
}

import_commands() {
  local file="$1"
  if [[ -z "$file" ]]; then
    echo -e "${RED}Usage: cmddict import <file.json>${RESET}"
    exit 1
  fi
  if [[ ! -f "$file" ]]; then
    echo -e "${RED}Error: File '$file' not found.${RESET}"
    exit 1
  fi
  local max_id
  max_id=$(jq 'map(.id) | max' "$DATA_FILE")
  local tmp
  tmp=$(mktemp)
  jq -s --argjson offset "$max_id" \
    '.[0] + (.[1] | to_entries | map(.value.id = (.key + $offset + 1) | .value))' \
    "$DATA_FILE" "$file" > "$tmp" && mv "$tmp" "$DATA_FILE"
  local count
  count=$(jq 'length' "$file")
  echo -e "${GREEN}✓ $count commands imported successfully!${RESET}"
}

interactive_menu() {
  while true; do
    local action
    action=$(printf "list\nsearch\nshow\nadd\nedit\ndelete\nfavorites\nfavlist\nquit" | \
      fzf --prompt="cmddict > " "${FZF_OPTS[@]}" --no-info)
    case "$action" in
      list)
        list_commands
        read -rp "  Press Enter to continue..." ;;
      search)
        read -rp "  Keyword: " kw
        search_commands "$kw"
        read -rp "  Press Enter to continue..." ;;
      show)
        local name
        name=$(jq -r '.[].name' "$DATA_FILE" | fzf --prompt="show > " "${FZF_OPTS[@]}")
        [[ -n "$name" ]] && show_command "$name"
        read -rp "  Press Enter to continue..." ;;
      add)
        add_command ;;
      edit)
        edit_command ;;
      delete)
        delete_command ;;
      favorites)
        local name
        name=$(jq -r '.[].name' "$DATA_FILE" | fzf --prompt="fav > " "${FZF_OPTS[@]}")
        [[ -n "$name" ]] && toggle_favorite "$name" ;;
      favlist)
        list_favorites
        read -rp "  Press Enter to continue..." ;;
      quit|"")
        echo -e "${GREEN}Bye!${RESET}"
        break ;;
    esac
  done
}

# --- Main ---
check_deps

case "$1" in
  list)     list_commands ;;
  search)   search_commands "$2" ;;
  show)     show_command "$2" ;;
  add)      add_command ;;
  edit)     edit_command ;;
  delete)   delete_command ;;
  fav)      toggle_favorite "$2" ;;
  favlist)  list_favorites ;;
  import)   import_commands "$2" ;;
  help)     show_help ;;
  "")       interactive_menu ;;
  *)        echo -e "${RED}Unknown command: $1${RESET}"; show_help ;;
esac
