# Changelog

## 3.10.2

### Security
- A farmer's profile is saved to the login list only from a browser that has logged in with that phone number.
- The Android app no longer allows unencrypted connections, mixed content or remote debugging. This takes effect with the next app build. Switch debugging on locally while developing, and don't commit it.

## 3.10.1

### Fixed
- The advisor's name in the chat header no longer runs into the call and voice buttons.
- The chat typing bar and the cart button stay inside the app frame on a computer.
- The login screen no longer shows a black strip at the top.
- The community screen shows its title instead of `nav.community`.
- The livestock, crop insurance and drone buttons fit on a phone.
- An empty cart no longer covers the camera buttons, and the camera view fills the screen.
- Alerts open for the district in the farmer's profile. They fell back to New Delhi when only the profile had the district.

### Changed
- Community posts and the disease list on the market screen say that they are samples.
- The doctor booking form and its confirmation say that it is a demo, and the form starts empty instead of with a made-up address, phone number and problem.
- Removed accuracy figures, "ICAR certified" lines and "live" labels that nothing in the app backed up.

## 3.10.0

### Fixed
- The chat and expert screens reach the server again. Since 3.9.24 a leftover variable stopped every question before it was sent, so the phone's small built-in engine answered instead of Gemini or the full knowledge engine.
- Android and iOS can read the app-link files in `.well-known/`.
- All 13 languages, the disease data and the camera guide are saved for offline use.
- Phones no longer show a second, drawn status bar with a pretend signal and battery.
- An error on the server no longer shows its internal text to the user.
- When GPS fails, the visit form asks for the address instead of filling in a made-up one.

### Changed
- Simulated services say that they are a demo: mandi prices, doctor visits, farm shop, drone and machinery booking, satellite layers, insurance proof, cattle muzzle ID, the named experts, the 72-hour field risk and the scan certificate.
- The scan result is called an estimate. It used to show 95% or more for every photo, a figure that nothing had measured.
- The scan report no longer looks like a certificate from ICAR and NABL signed by a scientist, and no longer links to a government-style address.
- Made-up phone numbers are gone. Call buttons on those screens ring the Kisan Call Centre.
- Screens can be zoomed, and form fields and pictures have names for screen readers.
- Two outside scripts that nothing used (TensorFlow and Razorpay) are no longer downloaded.

### Project
- Added a README, architecture notes, contributing and security guides, automatic tests and a GitHub workflow.
- Sorted scripts into `scripts/` and `tests/`, and removed one-off debug files.

Earlier changes are in the commit history.
