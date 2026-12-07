function cd2 --wraps=cd --description 'cd into a directory and open a second terminal there'
    cd $argv; or return

    # setsid detaches it from this shell, so closing this terminal
    # doesn't take the new one down with it.
    setsid -f alacritty --working-directory $PWD >/dev/null 2>&1
end
