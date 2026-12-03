# New prompt packs — filesystem, bootloader, terminal, Wayland, static host, shell

You are building one category for **One in a Krillion: Tech Dive**. The audience
is tech-curious people with a strong Linux/open-source bias.

For your category, produce a broad, valid answer set and grade every answer for
familiarity. Use the exact JSON schema below.

## Tiers

| Tier | Name | Meaning |
| --- | --- | --- |
| 1 | Plankton | The reflex answer almost everyone gives first. |
| 2 | Too Clever | A common "clever" second choice or meme answer. Use 2–5 per category. |
| 3 | Schooler | Familiar and solid; most tech-curious people know it. |
| 4 | Rare | Genuinely niche; you need to be in the field. |
| 5 | Deep Cut | Obscure, historical, specialist, or subculture-only. |
| 6 | One in a Krillion | Extremely obscure but valid. |

## Category definitions

- **filesystem** — filesystems, including local, network, distributed, and
  historical ones (ext4, XFS, Btrfs, ZFS, NTFS, FAT32, F2FS, ReiserFS, APFS,
  HFS+, UFS, NFS, CIFS, 9P, Lustre, CephFS, GlusterFS, bcachefs, SquashFS,
  JFFS2, UBIFS, ...). Not partition tables or disk-image formats.
- **bootloader** — bootloaders and boot managers (GRUB, systemd-boot, rEFInd,
  LILO, SYSLINUX, U-Boot, Barebox, RedBoot, Little Kernel/LK, OpenCore, Clover,
  Petitboot, kexecboot, ...). Not BIOS/UEFI firmware, not the OS kernel.
- **terminal** — terminal emulators (xterm, urxvt, Alacritty, kitty, Konsole,
  GNOME Terminal, WezTerm, Ghostty, foot, st, Terminator, Tilix, Guake,
  Yakuake, Windows Terminal, iTerm2, MinTTY, PuTTY, Hyper, Tabby, Warp, ...).
  Not shells, tmux/screen, or virtual consoles.
- **wayland** — Wayland compositors (Mutter, KWin, Sway, Hyprland, Weston,
  Wayfire, labwc, river, niri, SwayFX, Cage, Gamescope, Mir, Phoc, COSMIC,
  dwl, velox, hikari, ...). Not wlroots or Wayland protocol libraries.
- **statichost** — static-site hosting services (GitHub Pages, GitLab Pages,
  Codeberg Pages, Cloudflare Pages, Netlify, Vercel, Render, Railway, Surge,
  Neocities, Nekoweb, SourceHut Pages, Firebase Hosting, Deno Deploy,
  Koyeb, ...). Not CDNs or general VPS providers.
- **shell** — Unix/Linux command shells (Bash, sh, dash, ash, zsh, fish, ksh,
  mksh, yash, tcsh, csh, rc, es, Elvish, Nushell, Xonsh, Ion, Oils, ...).
  Not terminal emulators or general-purpose programming languages.

## Minimum answers

| Category | Minimum |
| --- | ---: |
| filesystem | 25 |
| bootloader | 20 |
| terminal | 25 |
| wayland | 20 |
| statichost | 18 |
| shell | 20 |

More is welcome if valid and not padding.

## Output schema

```json
{
  "category": "filesystem",
  "prompt": "Name a filesystem",
  "short": "Filesystem",
  "answers": [
    {
      "name": "ext4",
      "aliases": ["ext4 filesystem"],
      "tier": 1,
      "desc": "ext4 is the default journaling filesystem for many Linux distributions.",
      "wiki": "Ext4",
      "url": null
    }
  ],
  "invalid": [
    {
      "match": ["gpt"],
      "message": "GPT is a partition table, not a filesystem."
    }
  ]
}
```

Rules:
- Exact category id/prompt/short from your task.
- Every answer needs `name`, `tier`, `desc`; aliases/wiki/url optional.
- No duplicate names or alias collisions.
- Tier 2 is rare (2–5).
- `invalid` should have 3–6 common wrong answers with helpful messages.
- Use exact English Wikipedia titles when known; otherwise `null`.
- Write only your assigned `grades/new/out-*.json`. Do not modify other files.
- Validate with `python3 -m json.tool`.
- Return a short summary with counts and tier spread.
