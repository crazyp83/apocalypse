 README for Apocalypse by EpicLust
Welcome to Apocalypse, an immersive visual novel created by EpicLust using the Ren’Py engine. Set in a post-apocalyptic world, this game puts you in the role of a young, muscular hero who survived a nuclear catastrophe. Your mission is to build a harem, develop your skills, complete missions, and explore the dangerous lands around you. The ultimate goal is to avenge your family by overthrowing the tyrannical President-for-Life Trumpf. The future of humanity rests in your hands!

Table of Contents
1.  Game Overview
2.  System Requirements
3.  Installation Instructions
4.  Dependencies
5.  Gameplay Controls
6.  Credits
7.  Troubleshooting
8.  Disclaimer
9.  iOS with eSign

Game Overview
Apocalypse is a visual novel with RPG elements, where your choices shape the story and determine your relationships with various characters. As the protagonist, you’ll navigate a dystopian world filled with danger, humor, and romance. Key features include:
•  Harem Building: Recruit and romance a variety of characters to join your harem.
•  Skill Development: Improve your abilities in combat, mechanics, and more to survive the harsh environment.
•  Exploration: Discover new areas, complete missions, and uncover secrets in the post-apocalyptic landscape.
•  Story-Driven Choices: Your decisions impact the narrative, leading to multiple possible outcomes.
The game is designed for adult audiences and contains mature themes, including explicit content and humor.

System Requirements
To ensure a smooth gaming experience, your system should meet the following minimum requirements:
•  Operating System: Windows 7 or later, macOS 10.10 or later, or Linux (Ubuntu 16.04 or equivalent)
•  Processor: 1.8 GHz dual-core or faster
•  Memory: 2 GB RAM
•  Graphics: DirectX 9 compatible graphics card (for Windows) or OpenGL 2.0 compatible (for macOS/Linux)
•  Storage: At least 4 GB of available space (game size is approximately 3.57 GB)

Installation Instructions
Follow these steps to install and run Apocalypse:
1.  Download the Game:
	•  Obtain the game package from the official EpicLust Patreon page or authorized distributors.
	•  The game is available for Windows, macOS, Linux, and Android.
2.  Extract the Files:
	•  For PC (Windows, macOS, Linux): Extract the downloaded archive to a directory of your choice.
	•  For Android: Install the APK file directly on your device.
3.  Run the Game:
	•  On Windows: Navigate to the extracted folder and double-click Apocalypse.exe.
	•  On macOS: Open the extracted folder and run the Apocalypse application.
	•  On Linux: Execute the Apocalypse.sh script from the terminal.
	•  On Android: Launch the app from your device’s app drawer.

Dependencies
Apocalypse is built using the Ren’Py engine, which is included in the game package. No additional dependencies are required. However, ensure your system has the necessary graphics drivers installed for optimal performance.

Gameplay Controls
Apocalypse is primarily a visual novel, so gameplay is driven by dialogue choices and interactions. Here are the basic controls:
•  Mouse:
	•  Click to advance dialogue and make choices.
	•  Navigate menus and interact with in-game elements.
•  Keyboard:
	•  Press Space or Enter to advance dialogue.
	•  Use Esc to access the game menu (save, load, settings, etc.).
	•  Press C to access the in-game gallery (if available).
•  Touchscreen (Android):
	•  Tap to advance dialogue and make choices.
	•  Swipe or use on-screen buttons for menu navigation.
For more detailed gameplay mechanics, such as combat or skill development, refer to the in-game tutorials or the included hints guide.

Credits
•  Developer: EpicLust
•  Platform: Ren’Py
•  Genre: Visual Novel, RPG, Adult
•  Language: English
•  Censorship: None
Apocalypse features contributions from various artists, writers, and programmers. For a full list of credits, please refer to the in-game credits screen or the developer’s Patreon page.

Troubleshooting
If you encounter issues while playing Apocalypse, try the following solutions:
•  Game Fails to Start:
	•  Ensure your system meets the minimum requirements.
	•  Verify that you have the latest version of the Ren’Py engine (included in the game package).
	•  Check for any missing files or corrupted downloads. Re-download the game if necessary.
•  Performance Issues:
	•  Close background applications to free up system resources.
	•  Lower the game’s graphics settings via the in-game menu.
•  Bugs or Crashes:
	•  Check the developer’s Patreon or community forums for known issues and patches.
	•  Report any bugs to EpicLust’s support team via their official channels.
•  Android-Specific Issues:
	•  Ensure your device has sufficient storage and meets the minimum RAM requirements.
	•  If the game crashes on startup, try reinstalling the APK.
For additional help, consult the included hints guide or walkthroughs available online.

Disclaimer
Apocalypse is an adult game intended for players aged 18 and above. It contains explicit content, including sexual themes, violence, and mature humor. Player discretion is advised. The game is a work of fiction, and any resemblance to real persons or events is purely coincidental.

Thank you for playing Apocalypse by EpicLust. We hope you enjoy your journey through this post-apocalyptic world!

iOS with eSign
The iPhone build is an unsigned IPA. eSign downloads it, signs it with your certificate, and installs it. Finished IPAs are attached to GitHub Releases.

Pictures inside the IPA keep the pixel size stored in this repository. They are recompressed to WebP so the file stays under GitHub's 2 GB release limit. The game files in this repository are left unchanged. On an iPhone the scenes fill the screen.

Run a build
A build starts when you push to main, when you push a tag that starts with v, or when you start it yourself. Pushes that only change this readme or the docs folder do not start one.

To start it yourself: on GitHub open Actions, open "Build Ren'Py iOS App", and choose Run workflow.

The job runs on a Mac. When it finishes, open the Releases page. The release name looks like Apocalypse 1.0.12, and the file is Apocalypse.ipa.

The workflow signs in with the token GitHub Actions already provides. If creating the release fails with a permissions error, open Settings, then Actions, then General, and set Workflow permissions to "Read and write permissions".

Add the source in eSign
After the first successful build, add this source in eSign once:

https://raw.githubusercontent.com/crazyp83/apocalypse/main/docs/esign.json

1. Open eSign and go to the App Store tab.
2. Tap App Source, then the + button.
3. Paste the address above and add it.
4. Download Apocalypse from that source.
5. Open the app under Unsigned.
6. Choose Signature, select your certificate and profile, and install after signing.
7. The build's bundle id is com.crazyp83.apocalypse. If your certificate only allows a different id, change the bundle id on the signature screen before you sign.

You can also download Apocalypse.ipa from the GitHub Release in Safari and share the file into eSign. Use that if the download from the source stops early. GitHub's download link redirects, and some eSign versions handle that redirect better from Safari.

The phone needs a few gigabytes free. The app is landscape and needs iOS 15 or later. It will not open until eSign has signed it.

What to check on a phone
Confirm the source loads, the download finishes, and the signed app reaches the main menu with its pictures and saves. This game was written in Ren'Py 7.2, and the iPhone build uses Ren'Py 8.6.2. If a script from that older version does not run, Ren'Py shows an error screen. A screenshot of that screen shows what to fix. 