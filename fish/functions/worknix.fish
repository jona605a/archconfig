function worknix --wraps=nwnix --description 'cd to nobodywho and enter the nix devshell, with host GPU drivers usable'
    cd ~/work/nobodywho/
    and nwnix $argv
end
