#
# ~/.config/zsh/.zshrc
#
# Unlike .zshenv and .zprofile, .zshrc is used to configure your interactive shell
#

# --------------------------------------------------
# Propmt initialization
# --------------------------------------------------
if command -v starship >/dev/null 2>&1; then
    export STARSHIP_CONFIG="$HOME/.config/zsh/starship.toml"
    eval "$(starship init zsh)"
fi


# --------------------------------------------------
# Completion
# --------------------------------------------------

# Make Zsh's builtin completion initialization function available
zmodload zsh/complist
autoload -Uz compinit
# Initializes the completion system
compinit

# Enables an interactive completion menu navigatable with arrow keys
zstyle ':completion:*' menu select
# Try case-insensitive matches first, then partial words and substrings.
zstyle ':completion:*' matcher-list 'm:{[:lower:][:upper:]}={[:upper:][:lower:]}' 'r:|=*' 'l:|=* r:|=*'

# Complete at the cursor when editing an existing word.
setopt COMPLETE_IN_WORD


# --------------------------------------------------
# History
#
# History related keymaps
# <CTRL + r>: search for prev match in command history
# <CTRL + s>: search for a match forward
# <CTRL + G>: cancel history search
# --------------------------------------------------

# HISTFILE is the location of persistent command history
# HISTSIZE is the maximum commands retained in memory
# SAVEHIST is maximum commands saved to disk
HISTFILE="$XDG_STATE_HOME/zsh/history"
HISTSIZE=100000
SAVEHIST=50000

mkdir -p "${HISTFILE:h}"

# HIST_IGNORE_ALL_DUPS Removes older duplicate commands
# HIST_FIND_NO_DUPS Skips duplicate commands when searching history
# HIST_IGNORE_SPACE Doesn't record commands beginning with a space
# HIST_REDUCE_BLANKS Removes unnecessary whitespace from saved commands
setopt SHARE_HISTORY
setopt HIST_IGNORE_ALL_DUPS
setopt HIST_FIND_NO_DUPS
setopt HIST_IGNORE_SPACE
setopt HIST_REDUCE_BLANKS

# bindkey enables incremental reverse history search with <CTRL + r>
bindkey '^R' history-incremental-search-backward


# --------------------------------------------------
# Keyboard navigation
# --------------------------------------------------

# Use Emacs-style keybindings.
bindkey -e

# Treat slashes as word boundaries for Option+Backspace.
backward-kill-path-word() {
    local WORDCHARS=${WORDCHARS//\//}
    zle backward-kill-word
}
zle -N backward-kill-path-word
bindkey '\e^?' backward-kill-path-word
bindkey '\e^H' backward-kill-path-word

# Clear the screen and scrollback while preserving the current command line.
clear-terminal() {
    zle -I
    printf '\033[H\033[2J\033[3J'
    zle redisplay
}
zle -N clear-terminal
bindkey '\e[99~' clear-terminal


# --------------------------------------------------
# Command configurations
# --------------------------------------------------
alias ls='ls -G'

# use less for paged output and preserve terminal colors
export PAGER=less
export LESS=-R

