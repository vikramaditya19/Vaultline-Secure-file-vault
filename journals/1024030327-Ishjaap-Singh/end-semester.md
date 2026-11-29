# Vaultline End-Semester Log: Account Security, Fixes and Interface

**Contributor:** Ishjaap Singh  
**Roll / Registration Number:** 1024030327  
**Dates:** 29 and 30 November 2026

---

## What this stage was about

The mid-semester build could register, upload, share and revoke. For the end semester I wanted the security claims to hold up, the missing account features to exist, and a first-time visitor to understand what they were looking at.

I added key fingerprints, re-encryption on revoke, password change, an activity log, an idle lock, delete confirmation and tests that run on every push.

---

## Issues Faced & Solutions

### 1. The server could swap the owner's key

**Problem:** On upload, the browser locked the file key with the owner's public key as sent back by the server. A dishonest server could send its own key and read the file.

**Solution:** The browser now derives the public key from the private key it already holds.

### 2. Signing out did not always lock the vault

**Problem:** Sign-out waited for the server. If that call failed, the keys stayed in memory.

**Solution:** The keys are dropped whether or not the server answers.

### 3. Sessions and sign-in attempts had no limits

**Problem:** Sign-in attempts had no limit, and nothing retired old tokens. A password change would have left a stolen session working.

**Solution:** Each token is tied to the stored credential, so it stops working when the password changes. Sign-in routes are limited to 10 attempts a minute per address and email.

### 4. Large uploads were read into server memory

**Problem:** The server read the whole upload before checking its size.

**Solution:** Oversized requests are refused from their declared length, accepted files are copied in chunks, and rejected files are cleaned up.

### 5. Sharing and file pages did more work than needed

**Problem:** Sharing downloaded the whole file just to read its locked key. Retrying a failed file page reloaded the app, which signed the user out. Upload times were shifted by the local time zone.

**Solution:** Sharing reads only the file details, retry repeats only the request, and times are stored and sent as UTC.

### 6. Parts of the demo only pretended to work

**Problem:** Sharing in the demo was a timed animation, and some values on the homepage sample were made up.

**Solution:** Both now run the real encryption in the browser.

### 7. Merging the team's work

**Problem:** Work on `main` had moved while mine was in progress. Some incoming tests did not match what the helpers return, and others used placeholder values or never called the application.

**Solution:** I merged `main`, matched the useful tests to the code and removed the ones that tested nothing.

### 8. Simplifying the interface went too far

**Problem:** The team felt the screens had too much going on. My first pass stripped them down, and the product lost its character.

**Solution:** I restored the original design and fixed only what was broken. The lesson was that clutter and richness are not the same thing.

### 9. Layouts broke on smaller screens

**Problem:** On phones, file names were squeezed to a few pixels, buttons left the screen and words split in half. One page's styles were also affecting another's code blocks.

**Solution:** I checked every page at several widths, fixed the layout rules and made the shared styles specific.

### 10. First-time visitors got lost in the demo

**Problem:** Labels were technical, and later steps stopped with a message to go back and finish an earlier one.

**Solution:** Each step now says what to press, uses plain names, shows the file before and after, and prepares anything it needs.

### 11. A test failed at random

**Problem:** One cryptography test failed once and then passed on every rerun. Key generation is slow on purpose and could pass the default five-second limit on a busy machine.

**Solution:** I raised the time limit to 30 seconds.

### 12. The live site could not open the demo directly

**Problem:** Opening or refreshing `/demo` on Vercel showed "Page not found", because no rule sent page addresses to the app.

**Solution:** I added that rule in `vercel.json`.

---

## Still open

- The server is not hosted on the live site, so accounts work only on a local run. It needs a database and file storage that persist.
- Two peer test reports in the project report are waiting for testers from outside the team.
- The activity log cannot name a file after it has been deleted.

---

## Verification on 30 November 2026

- [x] 68 front-end tests and 15 API tests pass
- [x] Lint and production build pass
- [x] `npm audit` and `pip check` report no problems
- [x] 19 system tests pass in a browser against both services
- [x] GitHub Actions passes for both jobs

Details of each change are in the [changelog](../../CHANGELOG.md).
