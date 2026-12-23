<p align="center">
  <img src="docs/assets/banner.svg" alt="Achievement Labs Mobile — Achievement tools. Wherever you play." width="100%">
</p>

<h1 align="center">Achievement Labs Mobile</h1>

<p align="center">Free, source-available achievement, progress, and profile tools for Android, iPhone, and iPad.</p>

<p align="center">
  <a href="android/README.md"><img src="https://img.shields.io/badge/Android-Beta-83e6ad?style=flat-square" alt="Android beta guide"></a>
  <a href="mobile/README.md"><img src="https://img.shields.io/badge/iOS_17%2B-Beta-83e6ad?style=flat-square" alt="iOS 17 and later beta guide"></a>
  <a href="https://discord.gg/EY6AJpNfVu"><img src="https://img.shields.io/badge/Discord-Join_the_community-5865F2?style=flat-square&amp;logo=discord&amp;logoColor=white" alt="Join the Achievement Labs Discord"></a>
</p>

<p align="center">
  <a href="android/README.md"><img src="https://img.shields.io/badge/Get_started-Android-83e6ad?style=for-the-badge&amp;labelColor=14232b" alt="Get started with the Android beta"></a>
  <a href="mobile/README.md"><img src="https://img.shields.io/badge/Get_started-iPhone_%26_iPad-83e6ad?style=for-the-badge&amp;labelColor=14232b" alt="Get started with the iPhone and iPad beta"></a>
</p>

Bring Achievement Labs to your phone. Browse games and achievement progress, prepare queues with editable delays, and keep presence controls alongside your Game Session. Both apps also include an offline editor for supported exported Xbox 360 profiles.

<table>
  <tr>
    <td align="center" width="33%"><img src="docs/assets/ios-library.png" alt="iPhone Xbox library with profile summary, search, and game completion" width="260"></td>
    <td align="center" width="33%"><img src="docs/assets/android-session.png" alt="Android Game Session with title details, spoofing controls, and Auto Unlock queue" width="260"></td>
    <td align="center" width="33%"><img src="docs/assets/ios-profile-editor.png" alt="iPhone Xbox 360 editor showing a synthetic profile, backup export, and achievement selection" width="260"></td>
  </tr>
  <tr><td><b>Browse your library</b><br>iPhone / iPad</td><td><b>Manage a Game Session</b><br>Android</td><td><b>Edit an exported profile</b><br>iPhone / iPad</td></tr>
</table>

*Actual simulator/emulator screenshots from offline checks, using synthetic profiles and sample data. These previews do not demonstrate live achievement credit or console synchronization.*

## Explore the apps

| Feature | What you can do |
| --- | --- |
| **Xbox library** | Search and sort games, inspect achievement progress, and spot completed titles. |
| **Game Session** | Manage title presence and Auto Unlock with explicit start/stop controls, saved queues, and editable delays. |
| **Xbox 360 profiles** | Import a supported exported profile, edit selected achievements and timestamps, keep a backup, and export a signed working copy. Console/USB copying is a separate step. |
| **Microsoft sign-in** | Connect through the supported sign-in flow described in each platform guide. |
| **Event data** | Receive supported additions from the official public event feed. Coverage and edition restrictions vary by title. |
| **Appearance and session controls** | Customize the interface and choose the session options available on your platform. Background execution depends on Android or iOS. |

## Get started

| Platform | Availability | Start here |
| --- | --- | --- |
| **Android** | Standalone beta; build instructions and CI checks | [Android build and usage](android/README.md) |
| **iPhone / iPad** | Standalone beta; iOS/iPadOS 17+; device builds require signing | [iOS build and usage](mobile/README.md) |

### Install and update

Download official builds only from the [GitHub releases page](https://github.com/Achievement-Labs/achievement-labs-mobile/releases) or the [official Discord server](https://discord.gg/EY6AJpNfVu). An App Store or TestFlight release isn't offered.

- **Android:** install the signed `AchievementLabs-Android-<version>.apk`. The app checks for new releases, downloads them, checks each download against its published SHA-256 and confirms it is signed with the same key as the installed app, then opens Android's installer for you to confirm.
- **iPhone / iPad (AltStore or SideStore):** add the source `https://achievement-labs.github.io/achievement-labs-mobile/altstore.json` in AltStore or SideStore, then install Achievement Labs from it. New releases then show up as updates in AltStore or SideStore. The app includes a Live Activity widget extension, which uses one extra app ID on a free Apple account.
- **iPhone / iPad (other signing):** download the unsigned `AchievementLabs-iOS-<version>-UNSIGNED.ipa` and sign it your usual way, keeping the Live Activity extension. The app tells you when a newer release is available.

Editing achievement data can carry account risk on a live service. Use test accounts and keep profile backups. Request acceptance is separate from verified Xbox progress; console acceptance and synchronization of exported profiles still require device validation. See [Xbox 360 details](docs/mobile-xbox360.md) and each platform guide for current limits.

## Join the community

- **Talk and share feedback:** [Achievement Labs Discord](https://discord.gg/EY6AJpNfVu).
- **Report a bug or request a feature:** [open a mobile issue](https://github.com/Achievement-Labs/achievement-labs-mobile/issues), including your platform, app version, and reproduction steps. Remove credentials and private profile files.
- **Contribute:** open a focused pull request against this repository's `main` branch. See the platform guides for build and validation steps.
- **Follow development:** star the repository or watch the activity that interests you.

<details>
<summary><strong>Developer guide, repository layout, and migration</strong></summary>

Android uses Java/WebView; iOS uses Swift/SwiftUI. The shared offline Xbox 360 editor lives in `mobile/Shared360`. Build workflows are included for both platforms.

| Path | Contents |
| --- | --- |
| `android/` | Android app and build instructions |
| `mobile/` | iOS app, shared profile editor, and resource preparation tools |
| `catalog/` | Title data |
| `assets/` | Shared app icon |

Run `python mobile/tools/prepare_catalogue.py` before either build. It stages only achievement packs, hubs and totals: the apps ship no event data and download it from the signed catalog (`Achievement-Labs/achievement-labs-catalog`, `mobile/v2/`). The existing pinned `prepare_360.py` download is still required for the approved shared signing resource. Follow the full [Android](android/README.md) or [iOS](mobile/README.md) instructions for remaining dependencies and signing requirements.

App update checks target this repository. Event data comes from the official public event feed. See [migration and pending contributions](docs/repository-split.md) for source provenance and release continuity.

</details>

## Credits

See the [project history and migration notes](docs/repository-split.md) for source provenance and contributor history. Existing attribution and licensing of contributed source are retained.

## Disclaimer

Achievement Labs is an independent project. It is not affiliated with, endorsed by or connected to Gamerscore Labs, XAU Mobile, or any other app or project, including forks, copies or rebranded versions of Achievement Labs, other achievement unlockers, or Microsoft, Xbox or any game publisher.

**If you did not get this app from the GitHub releases page or the official Discord server, then you may have a compromised application.** Official builds are published only on the [Achievement Labs mobile releases page](https://github.com/Achievement-Labs/achievement-labs-mobile/releases) and in the [official Achievement Labs Discord server](https://discord.gg/EY6AJpNfVu). Apps distributed under another name or from any other source are not Achievement Labs and are not supported by it.

Xbox and related marks belong to Microsoft Corporation. Game names, artwork and achievement data belong to their respective owners.

## License

Achievement Labs is source-available, not open source. You may read the code, build it for your own personal use and send contributions, but you may not redistribute, rebrand or publish builds of it. See [LICENSE](LICENSE). Third-party components keep their own licenses; see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md). Official builds come only from the GitHub releases page and the official Discord server.
