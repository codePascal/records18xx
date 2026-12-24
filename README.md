18xx Transcript Database
========================

![GitHub Tag](https://img.shields.io/github/v/tag/codePascal/records18xx)

![Endpoint Badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/codePascal/records18xx/refs/heads/main/badges/1817.json)
![Endpoint Badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/codePascal/records18xx/refs/heads/main/badges/1830.json)
![Endpoint Badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/codePascal/records18xx/refs/heads/main/badges/1846.json)
![Endpoint Badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/codePascal/records18xx/refs/heads/main/badges/1882.json)
![Endpoint Badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/codePascal/records18xx/refs/heads/main/badges/1889.json)

A repository that hosts game transcripts from [18xx.games](https://18xx.games/).

Features
--------

* A growing collection of plain game transcripts of various game variants (e.g.,
  1830, 1889).
* Consistent file structure making it easy to iterate and analyse.

Usage
-----

The database is published as `database.tar.gz` with each
[release](https://github.com/codePascal/records18xx/releases).
Download the latest version and extract it on a desired location on your
machine. Suggested location is `~/.database18xx`.

```bash
curl -LO https://github.com/codePascal/records18xx/releases/latest/download/database.tar.gz
mkdir -p ~/.database18xx
tar -xzf database.tar.gz -C ~/.database18xx
```

Each release also contains:

* `database.tar.gz.sha256`: Checksum of the tarball, verify with
  `sha256sum -c database.tar.gz.sha256`.
* `index.csv`: One row per transcript, e.g., to skip abandoned games.

| Column                   | Description                                         |
|--------------------------|-----------------------------------------------------|
| `game`, `id`             | 18xx variant and game ID                            |
| `start_date`, `end_date` | First and last date, empty if there is none         |
| `players`                | Number of players, empty if the game has no result  |
| `optional_rules`         | 1 if optional rules were used                       |
| `ended_manually`         | 1 if a player ended the game manually               |
| `game_over`              | 1 if the transcript contains the final result       |
| `bytes`                  | Size of the transcript                              |

Database structure
------------------

Each game variant has a corresponding folder, named equal to its 18xx variant.
Within that folder, individual transcripts are saved as .txt files in a folder
called equal to the transcript name.

```
database.tar.gz
├───1817
│   ├───1817_123456
│   │   └───1817_123456.txt
│   └───...
└───1830
    ├───1830_123456
    │   └───1830_123456.txt
    └───...
```

Transcript names follow a consistent naming convention:

```
<game_type>_<game_id>
```

* `game_type`: Abbreviation of the 18xx variant (e.g., 1830, 1889)
* `game_id`: The 6-digit game ID

Publishing a release
--------------------

1. Copy the new `database.tar.gz` into the repository folder (it is ignored by
   git) and check it, then update the badges:

   ```bash
   python check_database.py
   python update_stats.py
   ```

2. Update `CHANGELOG.md` and merge it to `main` together with the badges.
3. Create a [new release](https://github.com/codePascal/records18xx/releases/new)
   with a new tag, attach `database.tar.gz` and save it as **draft**.
4. Run the [Release workflow](https://github.com/codePascal/records18xx/actions/workflows/release.yml)
   with that tag. It checks the tarball and the badges and attaches the index
   and the checksum. Do not publish the release if a check fails.
5. Publish the draft. This creates the tag and requires admin rights.
