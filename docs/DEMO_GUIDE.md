# Demo guide

About ten minutes. Start both services as in the [README](../README.md).

## Setup

Use two browser windows, one of them private, so two accounts can be open at once. Use throwaway accounts on your own machine:

| Role | Email | Password |
|---|---|---|
| Owner | `owner@example.com` | `VaultDemo2026Owner` |
| Recipient | `friend@example.com` | `VaultDemo2026Friend` |

Do not refresh the page during the demo. Keys live in memory, so a refresh signs you out (worth saying if asked).

## 1. Walkthrough page (2 minutes)

Open `/demo`. It runs the real cryptography in the browser on sample data and needs no backend. Its six steps are Your Password, Lock a File, What Gets Stored, Share It, Try to Break It and Who Sees What. The coloured bar at the top of each step says what to press. Show Lock a File and Try to Break It if time is short.

## 2. The password never leaves (2 minutes)

1. Open the browser's Network tab and register the owner.
2. Show the request body: a proof, a salt and keys, but no password.
3. Register the recipient in the private window.

## 3. Upload and share (2 minutes)

1. Upload a file as the owner. Show that the upload request holds only ciphertext and encoded fields, with no filename.
2. Click **Share**, enter the recipient, click **Check key**.
3. Open **Settings** in the recipient window and compare the two fingerprints aloud.
4. Click **Share file**.
5. In the recipient window open **Shared with me** and download. The original name and content come back.

## 4. Revoke and re-encrypt (2 minutes)

1. Reopen the share window as the owner. Leave **Re-encrypt with a new key when revoking** ticked and click **Revoke**.
2. In the recipient window switch to another page and back: the file is gone.
3. As the owner, download the file to show it still opens.

## 5. Account security (2 minutes)

1. Open **Activity** as the owner and walk through the events.
2. In the recipient window change the password in **Settings**, sign out, and sign in with the new one.
3. Mention the 15-minute lock and the limit on sign-in attempts.

## Likely questions

**Isn't HTTPS enough?** HTTPS protects data on the way. The server still receives plaintext. Here it only receives ciphertext.

**What if the database leaks?** The thief gets ciphertext, wrapped keys, emails, sizes and sharing relationships. To open anything they must guess a password, slowed by PBKDF2 and Argon2id.

**What if the server lies about a public key?** Compare fingerprints. The app warns if a key changes after first use. It cannot protect the very first share without that comparison.

**Can a malicious server still win?** Yes, by serving altered JavaScript. See [what is not protected](SECURITY.md#what-is-not-protected).

**Why re-encrypt on revoke?** Deleting the share stops downloads through this server. A new key also makes a saved copy of the old key useless against the new ciphertext. A file already saved stays saved.

**Why does changing the password not re-encrypt files?** Files are locked with their own keys, which are wrapped for your RSA key. Only that private key depends on the password.
