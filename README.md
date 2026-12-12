# operator-tools

Every tool of osmo-operator's `tools/` (112 entries, commit 91d4998), **one Debian package
each**: `operator-tool-<name>`. Installing a tool's package gives that tool; `operator-tools`
wants them all. `operator-full tools` lists them and selects them one by one.

- **10 tools live here**, in `tools/`, installed into `/opt/GSM/operator-tools/tools/`:
  no module was the right home for them (they still expect osmo-operator's tree: `web/`,
  `start.sh`, the DSP test layout).
- **100 tools are held by a module** (`ELSEWHERE`): their package installs nothing and depends
  on the module's package (`osmo-banc-<module>`, `osmo-gtk`), which puts the tool in
  `/opt/GSM/<module>/`. So no tool is shipped twice.

- **Every tool is a command in `/usr/bin`**: `osmo-<name>` (or `<name>` when it already says osmo:
  `osmo-panel`, `conky-osmo-status`), a two-line launcher in `bin/` that runs the tool where it is
  (`exec bash /opt/GSM/<module>/<path> "$@"`), so it still finds its neighbours. Not for a folder
  (`kconfig`, `softsim`), a `.conf`, a library (`_mode.sh`), nor the tools of osmo-gtk and pmos (they put
  their commands in `/usr/bin` themselves: `operator-tool-osmo-pmos` only selects `osmo-banc-pmos`, no second
  `/usr/bin/osmo-pmos`).
- **What the osmo-gtk window runs is here too** (`ELSEWHERE-GTK`, by hand: it was not in osmo-operator's
  `tools/`): the checks of `ss7` (`osmo-global-check`, `osmo-check-all`, `osmo-ss7-check` ...),
  `osmo-start` and `osmo-launch` (scheduler), `osmo-magnetite-c139`, `osmo-test-console`, `osmo-addition`;
  and what the launchers of the desktop module run (`osmo-claude`, `osmo-tutorial`: heredocs of osmo-operator's ISO
  before).
  osmo-gtk takes a tool from its command first. `operator-full` depends on `operator-tools`: the full
  bench, and its ISO, have them all.

    sudo apt install operator-tool-osmo-panel     # one tool (here: osmo-banc-desktop comes with it)
    sudo apt install operator-tools               # all of them
    operator-full tools                           # the list, installed or not; select, deselect

## Here (tools/)

| package | tool | Depends |
|---|---|---|
| `operator-tool-daram-sweep` | `daram_sweep.sh` | bash |
| `operator-tool-dsp-dump-diff` | `dsp-dump-diff.py` | python3 |
| `operator-tool-dsp-dump-test` | `dsp-dump-test.sh` | bash, operator-tool-dsp-dump-diff |
| `operator-tool-env-dependances` | `env-dependances.py` | python3 |
| `operator-tool-globals-complet` | `globals-complet.py` | operator-tool-osmo-reglages, python3 |
| `operator-tool-osmo-db` | `osmo-db.py` | python3 |
| `operator-tool-osmo-inscription` | `osmo-inscription.py` | python3 |
| `operator-tool-osmo-reglages` | `osmo-reglages.py` | operator-tool-globals-complet, python3 |
| `operator-tool-osmo-suite` | `osmo-suite.sh` | bash |
| `operator-tool-start-config` | `start-config.sh` | bash |

## Held by a module

| module | tools |
|---|---|
| `4g` | `osmo-epc`, `osmo-lte`, `osmo-lte-install` |
| `addition` | `osmo-drivers`, `osmo-extras-install`, `osmo-firmwares-install`, `osmo-supplements-firstboot` |
| `build` | `features`, `kconfig`, `make-docker-image`, `menuconfig`, `osmo-gcc-alternatives`, `osmo-git-update`, `osmo-iso-gtk`, `osmo-patches-apply` |
| `capture` | `grgsm-relay-decode`, `matrix`, `osmo-ts-probe`, `osmo-wireshark-root` |
| `ciphering` | `osmo-chiffrement` |
| `desktop` | `conky-osmo-status`, `console-font-katakana`, `gnome-extensions-install`, `grub-theme-render`, `neuralyser-gif`, `osmo-balise`, `osmo-balise-pose`, `osmo-banner`, `osmo-dino`, `osmo-fond`, `osmo-fond-antenne`, `osmo-fond-bleu`, `osmo-fond-repos`, `osmo-fonds-menage`, `osmo-info`, `osmo-launcher`, `osmo-moon`, `osmo-panel`, `osmo-topzone`, `osmo-wallpaper`, `overlay-draw`, `paysage-render`, `plymouth-installer`, `plymouth-render`, `plymouth-render-chrome`, `plymouth-render-gif`, `screenfetch-art`, `unimatrix`, `wallpaper-render` |
| `doc` | `dockerfile-to-install-md`, `full-qmd`, `full-text` |
| `dongle` | `at-cmd`, `huawei-at`, `osmo-dongle-call`, `osmo-dongle-install`, `osmo-dongle-passerelle`, `osmo-dongle-sms` |
| `fft` | `fft`, `fft-global`, `fft2`, `osmo-fft-snap` |
| `fleet` | `osmo-firmware-seul`, `osmo-ms-ajouter` |
| `gapk` | `osmo-hr-transcodeur` |
| `lora-link` | `lora-ptt`, `osmo-lora-voice` |
| `magnetite` | `freecalypso-fetch`, `osmo-demarrage-magnetite` |
| `node` | `osmo-op` |
| `ofono` | `osmo-ofono-bridge`, `osmo-phonesim-banc`, `osmo-ril-atmodem` |
| `operator` | `status` |
| `osmo-gtk` | `ic-gtk`, `osmo-c123-gtk`, `osmo-gtk-fft`, `osmo-gtk-nav`, `osmo-gtk-pilote`, `osmo-gtk-presentation`, `osmo-gtk-run`, `osmo-gtk-style`, `osmo-gtk-trames`, `osmo-ms-pont` |
| `pmos` | `osmo-pmos`, `osmo-pmos-build`, `osmo-pmos-install`, `osmo-pmos-qemu`, `osmo-pmos-setup` |
| `scheduler` | `osmo-banc-bouton`, `osmo-banc-cmd`, `vty-connect`, `vty-menu` |
| `security` | `osmo-telecom-boot` |
| `sim` | `osmo-sim`, `osmo-sim-install`, `softsim` |
| `wan` | `osmo-banc-args`, `vbox-wan-lab` |
| `wireguard` | `osmo-wg` |

`osmo-banc-addition` and `osmo-banc-pmos` are not in the PPA yet: `operator-tools` only
recommends their tools.

## Maintenance

    ./carte.py MODULES_DIR        # ELSEWHERE, from a clone of each module (and osmo-gtk)
    ./gen-debian.py               # TOOLS, debian/control, debian/*.install (--check: up to date?)

A tool's Depends are read in its code: its interpreter, its Python imports outside the
standard library (mapped to Debian packages), the other tools it names. What the code does not
say goes into `deps-extra`.
