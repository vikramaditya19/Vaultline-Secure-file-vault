"""The written content of the project report: tables, use cases and stories."""

COVER = {
    "title": "VAULTLINE: SECURE ENCRYPTED FILE VAULT",
    "course": "UCS 503 Software Engineering Project Report",
    "evaluation": "END-Semester Evaluation",
    "students": [
        "(1024030327) Ishjaap Singh",
        "(1024030315) Vikramaditya",
        "(1024030318) Sukhansh Mittal",
    ],
    "year": "BE Third Year, CSE",
    "group": "Group No: __________",
    "faculty": "Ms. Bansal",
    "department": "Computer Science and Engineering Department",
    "institute": "TIET, Patiala",
    "month": "November 2026",
}

# (number, title) in the order of the course template.
CONTENTS = [
    ("1.", "Project Selection Phase"), ("1.1", "Software Bid"), ("1.2", "Project Overview"),
    ("2.", "Analysis Phase"), ("2.1", "Use Cases"), ("2.1.1", "Use-Case Diagrams"), ("2.1.2", "Use Case Templates"),
    ("2.2", "Activity Diagram and Swimlane Diagrams"), ("2.3", "Data Flow Diagrams (DFDs)"),
    ("2.3.1", "DFD Level 0"), ("2.3.2", "DFD Level 1"), ("2.3.3", "DFD Level 2"),
    ("2.4", "Software Requirement Specification in IEEE Format"), ("2.5", "User Stories and Story Cards"),
    ("3.", "Design Phase"), ("3.1", "Class Diagram"), ("3.2", "Sequence Diagram"),
    ("3.3", "Collaboration Diagram"), ("3.4", "State Chart Diagrams"),
    ("4.", "Implementation"), ("4.1", "Component Diagrams"), ("4.2", "Deployment Diagrams"), ("4.3", "Screenshots"),
    ("5.", "Testing"), ("5.1", "Test Plan"), ("5.2", "Test Cases"), ("5.3", "Test Reports by Peers"),
]

# ---------------------------------------------------------------- 1. selection

BID = [
    ["Project title", "Vaultline: Secure Encrypted File Vault"],
    ["Problem", "Ordinary cloud storage can read the files it holds. A breach, an insider or a legal demand at the "
                "provider exposes their contents."],
    ["Proposed solution", "A web application that encrypts every file in the user's browser. The server stores only "
                          "ciphertext and wrapped keys, and sharing works by wrapping a file's key for each reader."],
    ["Objectives", "Keep passwords, private keys, file keys and plaintext in the browser.\v"
                   "Share and revoke access without handing the server a usable key.\v"
                   "Give users a way to verify who they are sharing with.\v"
                   "Deliver a tested, documented application that runs without database setup."],
    ["In scope", "Accounts, encrypted upload and download, sharing, revocation, password change, activity log, "
                 "idle locking, a demonstration page."],
    ["Out of scope", "Mobile applications, password recovery, files above 100 MB, collaborative editing, "
                     "a production deployment."],
    ["Technology", "React 18, Vite, Web Crypto API; FastAPI, SQLAlchemy, SQLite or PostgreSQL; Vitest and pytest."],
    ["Deliverables", "Source code, automated tests, technical documentation, engineering journals and this report."],
]

TEAM = [
    ["Ishjaap Singh", "1024030327", "Integration, authentication, interface, demo, tests, documentation"],
    ["Vikramaditya", "1024030315", "Frontend core, browser-side encryption, unit tests, layout fixes"],
    ["Sukhansh Mittal", "1024030318", "Backend foundation, database models and migrations"],
]

FEASIBILITY = [
    ["Technical", "Every cryptographic primitive needed is built into modern browsers through the Web Crypto API. "
                  "The server side uses established Python libraries."],
    ["Operational", "The user only needs a browser. The server runs with two commands and uses SQLite by default."],
    ["Economic", "All languages, libraries and tools used are free and open source."],
]

RISKS = [
    ["A user forgets their password", "Files cannot be recovered", "State this clearly at registration"],
    ["The server returns a false public key", "Shared files could be read by the server",
     "Key fingerprints, pinning and a warning on change"],
    ["The server sends altered application code", "Passwords and keys could be captured",
     "Documented as the main limit of browser-based encryption"],
    ["Password guessing", "Account takeover", "Slow key derivation, Argon2id hashing and rate limits"],
    ["Large files exhaust memory", "Browser or server instability", "100 MB limit and chunked writes on the server"],
]

OVERVIEW = [
    "Vaultline is a web-based file vault in which files are encrypted before they leave the user's computer. A user "
    "registers with an email address and a password. The browser derives two values from the password: a login proof "
    "that is sent to the server, and a wrap key that never leaves the browser. It also creates an RSA key pair and "
    "stores the private half on the server only in encrypted form.",
    "Each uploaded file receives its own random AES-256 key. The browser encrypts the file and its name and type, "
    "then wraps the file key with the owner's public key. Sharing wraps the same file key with the recipient's "
    "public key, so a file is stored once however many people can read it. Before sharing, the owner sees a "
    "fingerprint of the recipient's key and can compare it with the one the recipient sees.",
    "The owner can revoke access, optionally re-encrypting the file under a new key. Users can change their password "
    "without re-encrypting any file, review an activity log, and are locked out automatically after fifteen minutes "
    "without input.",
]

FEATURES = [
    ["Registration and sign-in", "Browser key derivation; the server stores an Argon2id hash of the login proof"],
    ["Encrypted storage", "Per-file AES-256-GCM keys; file names and types encrypted as well"],
    ["Sharing", "Per-recipient RSA-OAEP envelopes with fingerprint verification"],
    ["Revocation", "Removes access; can re-encrypt the file for everyone who keeps it"],
    ["Account security", "Password change, activity log, idle lock, rate limiting"],
    ["Demonstration", "A guided six-step page that runs the real cryptography with no server"],
    ["Homepage sample", "Encrypts a sample in the browser and shows what the server would receive"],
]

# ---------------------------------------------------------------- 2. analysis


def _steps(*items):
    return "\v".join(f"{number}. {item}" for number, item in enumerate(items, 1))


def use_case(code, name, actors, goal, before, main, alternate, errors, after):
    return [
        ["Use case ID", code], ["Name", name], ["Actors", actors], ["Description", goal],
        ["Preconditions", before], ["Main flow", main], ["Alternate flows", alternate],
        ["Exceptions", errors], ["Postconditions", after],
    ]


USE_CASES = [
    use_case("UC-01", "Register", "Visitor", "Create an account and its keys.", "The email is not yet registered.",
             _steps("The visitor enters an email, a password and a confirmation.",
                    "The browser validates them.",
                    "The browser makes a salt, derives the login proof and wrap key, and makes an RSA key pair.",
                    "The browser encrypts the private key and sends the account data.",
                    "The server hashes the proof, stores the account and returns a token.",
                    "The dashboard opens."),
             "A weak or mismatched password is reported and nothing is sent.",
             "Existing email: \"An account with this email already exists.\"\vMore than ten attempts a minute: refused.",
             "The account exists and the vault is unlocked."),
    use_case("UC-02", "Sign in", "Registered user", "Unlock the vault.", "An account exists.",
             _steps("The user enters email and password.", "The browser requests the stored salt.",
                    "It derives the login proof and wrap key.", "The server verifies the proof and returns a token "
                    "and the encrypted private key.", "The browser decrypts the private key."),
             "The user returns to the page they were redirected from.",
             "Unknown email is reported.\vWrong password: \"Incorrect email or password.\" and a log entry.\v"
             "Too many attempts: asked to wait.",
             "Keys are held in memory only."),
    use_case("UC-03", "Upload a file", "File owner", "Store a file so that only authorized people can read it.",
             "The vault is unlocked.",
             _steps("The owner drops or chooses files.", "For each, the browser creates a file key.",
                    "It encrypts the content and the metadata.", "It wraps the file key with the owner's public key.",
                    "It uploads ciphertext, encrypted metadata and the envelope.",
                    "The file appears in the list."),
             "Several files are processed one after another with progress shown.",
             "Over 100 MB: refused in the browser.\vServer failure: the partial file is removed and an error shown.",
             "The server holds ciphertext and a wrapped key; an event is logged."),
    use_case("UC-04", "Download a file", "File owner, Recipient", "Recover a file's original content.",
             "The vault is unlocked and the user owns the file or it is shared with them.",
             _steps("The user chooses Download.", "The server checks access and sends ciphertext and the user's "
                    "envelope.", "The browser unwraps the file key.", "It decrypts and verifies the content.",
                    "The file is saved under its original name."),
             "Download can start from the list or from the file's detail page.",
             "No access: \"File not found.\"\vModified ciphertext or wrong key: decryption fails and nothing is saved.",
             "The download is logged for the owner and the reader."),
    use_case("UC-05", "Share a file", "File owner", "Give another registered user access.",
             "The owner has the file and the recipient has an account.",
             _steps("The owner opens the share window and enters an email.",
                    "The browser fetches the public key and shows its fingerprint.",
                    "The owner compares it with the recipient and chooses Share file.",
                    "The browser unwraps the file key and wraps it for the recipient.",
                    "The server stores the envelope.", "The fingerprint is remembered."),
             "If the key differs from the remembered one, the owner must confirm the new fingerprint first.",
             "Own email, unknown email or a repeat share is refused.",
             "The recipient sees the file under Shared with me."),
    use_case("UC-06", "Revoke access", "File owner", "Stop a recipient from reading a file.",
             "The file is shared with that recipient.",
             _steps("The owner chooses Revoke, with re-encryption ticked by default.",
                    "The browser checks the keys of everyone who keeps access.",
                    "It downloads, decrypts and re-encrypts the file under a new key.",
                    "It wraps the new key for each remaining reader.",
                    "The server replaces the file and envelopes and removes the share."),
             "With re-encryption unticked, only the share is removed.",
             "A remaining reader's key has changed: nothing is altered.\vThe share list changed meanwhile: "
             "the server answers 409 and keeps the old file.",
             "The revoked user cannot download; an event is logged. Copies already saved are unaffected."),
    use_case("UC-07", "Change password", "Registered user", "Replace the password without re-encrypting files.",
             "The vault is unlocked.",
             _steps("The user enters the current and new passwords.",
                    "The browser decrypts the private key with the old wrap key.",
                    "It makes a new salt, proof and wrap key and encrypts the private key again.",
                    "The server verifies the old proof and stores the new values.", "A new token is issued."),
             "None.",
             "Wrong current password: refused.\vNew password weak, unchanged or mismatched: reported.",
             "Earlier tokens stop working; files and shares are unchanged."),
    use_case("UC-08", "Delete a file", "File owner", "Remove a file for everyone.", "The owner has the file.",
             _steps("The owner chooses Delete.", "A prompt explains that this cannot be undone.",
                    "The owner confirms.", "The server removes the record, shares and ciphertext."),
             "Cancel leaves the file unchanged.", "A non-owner is refused with \"Only the file owner can delete "
             "this file.\"",
             "The file is gone for all users; an event is logged."),
]

# ---------------------------------------------------------------- SRS (IEEE 830)

SRS_DEFINITIONS = [
    ["AES-GCM", "Symmetric encryption that also detects modification"],
    ["RSA-OAEP", "Public-key encryption used to wrap file keys"],
    ["PBKDF2", "Deliberately slow derivation of key material from a password"],
    ["HKDF", "Derivation of separate keys from one secret"],
    ["File key", "The random key that encrypts one file"],
    ["Envelope", "A file key encrypted for one reader"],
    ["Login proof", "The value derived from the password that the server verifies"],
    ["Fingerprint", "A short digest of a public key that people can compare"],
]

SRS_REFERENCES = [
    "IEEE Std 830-1998, Recommended Practice for Software Requirements Specifications.",
    "W3C Web Cryptography API.",
    "NIST SP 800-38D (Galois/Counter Mode) and NIST SP 800-132 (password-based key derivation).",
    "RFC 5869 (HKDF), RFC 7519 (JSON Web Token), RFC 9106 (Argon2).",
]

USER_CLASSES = [
    ["Visitor", "Not signed in. Can read the landing page, run the demonstration and register."],
    ["File owner", "A signed-in user acting on their own files: upload, share, revoke, delete."],
    ["Recipient", "A signed-in user reading files that others shared with them."],
]

FUNCTIONAL = [
    ["FR-01", "Registration", "Email, password",
     "Derive keys in the browser, store hash, salt, public key and encrypted private key", "Token; unlocked vault"],
    ["FR-02", "Sign-in", "Email, password", "Return the stored salt, verify the proof", "Token and encrypted key"],
    ["FR-03", "Local encryption", "File", "Encrypt content and metadata under a new key", "Ciphertext"],
    ["FR-04", "Upload", "Ciphertext, envelope", "Store without decrypting", "File record"],
    ["FR-05", "List and download", "Token, file ID", "Check access, return data and the reader's envelope",
     "Decrypted file in browser"],
    ["FR-06", "Delete", "File ID", "Owner only; remove record, shares and ciphertext", "Confirmation"],
    ["FR-07", "Share", "File, recipient email", "Wrap the file key for the recipient", "Share record"],
    ["FR-08", "Key verification", "Recipient key", "Show fingerprint; compare with remembered value",
     "Warning on change"],
    ["FR-09", "Revoke", "File, recipient", "Remove the share", "Access ends"],
    ["FR-10", "Re-encrypt on revoke", "File, recipients", "New key and envelopes, replaced in one request",
     "Old key useless for new file"],
    ["FR-11", "Change password", "Old and new password", "Re-encrypt the private key only", "New token"],
    ["FR-12", "Activity log", "Account events", "Record and list events for the people involved", "Activity page"],
    ["FR-13", "Idle lock", "Time without input", "Drop keys after 15 minutes", "Sign-in required"],
    ["FR-14", "Rate limiting", "Sign-in requests", "10 a minute per address and email, 60 per address",
     "HTTP 429"],
    ["FR-15", "Demonstration", "Sample or chosen file", "Run each cryptographic step locally",
     "Results on screen"],
]

INTERFACES = [
    ["User", "Responsive web pages: landing, demonstration, register, sign-in, dashboard, files, file details, "
             "shared with me, activity, settings."],
    ["Hardware", "Any computer or phone able to run a current browser. No special hardware."],
    ["Software", "A browser with the Web Crypto API; Python 3.10 or newer and Node.js 22.13 or newer to run the "
                 "application; SQLite or PostgreSQL."],
    ["Communication", "JSON and multipart requests under /api with a bearer token. HTTPS is required outside "
                      "localhost, because browsers offer Web Crypto only in secure contexts."],
]

PERFORMANCE = [
    ["NFR-P1", "Files up to 100 MB are accepted; larger ones are refused before or during upload."],
    ["NFR-P2", "Sharing transfers one 384-byte envelope, whatever the file size."],
    ["NFR-P3", "Password derivation uses 600,000 PBKDF2 iterations, accepting a short delay at sign-in."],
    ["NFR-P4", "The server writes and serves ciphertext in 64 KB chunks."],
]

ATTRIBUTES = [
    ["Security", "No plaintext, password, wrap key or file key reaches the server. The unlocked private key cannot "
                 "be exported by page scripts. Access checks guard every file route."],
    ["Reliability", "A failed upload or re-encryption leaves the previous state intact."],
    ["Availability", "A single-server demonstration system; no uptime target."],
    ["Maintainability", "Separate interface, session, cryptography, service, route and model layers; automated "
                        "tests run in continuous integration."],
    ["Portability", "Runs on Windows, macOS or Linux; SQLite or PostgreSQL by configuration."],
    ["Usability", "Plain-language errors, a confirmation before destructive actions, and a guided demonstration that "
                  "works from phone to desktop widths."],
]


def story(code, title, priority, role, want, benefit, accept):
    return [[code, title], ["Priority", priority], ["As a", role], ["I want", want], ["So that", benefit],
            ["Accepted when", accept]]


STORIES = [
    story("US-01", "Create an account", "High", "new user", "to register with an email and password",
          "I have a private vault.", "Weak passwords are refused and the dashboard opens after registration."),
    story("US-02", "Sign in", "High", "registered user", "to sign in on any browser", "I can reach my files.",
          "The same password unlocks the vault on every sign-in; a wrong one is refused."),
    story("US-03", "Upload privately", "High", "file owner", "my files encrypted before they are sent",
          "the server cannot read them.", "The stored data contains no file content, name or type."),
    story("US-04", "Get my file back", "High", "file owner", "to download and open a file",
          "I can use it again.", "Name and content match the original."),
    story("US-05", "Share a file", "High", "file owner", "to give a colleague access",
          "they can read it without my password.", "The colleague can download it."),
    story("US-06", "Verify the recipient", "Medium", "file owner", "to compare a key fingerprint",
          "I know I am sharing with the right person.", "Both people see the same value; a change is flagged."),
    story("US-07", "Take access away", "High", "file owner", "to revoke a recipient and re-encrypt",
          "their old key is useless.", "They can no longer download; others still can."),
    story("US-08", "Delete safely", "Medium", "file owner", "to be asked before a file is deleted",
          "I do not lose it by accident.", "Nothing happens until I confirm."),
    story("US-09", "Change my password", "Medium", "registered user", "to change my password",
          "a leaked password stops working.", "Old password and old tokens fail; files still open."),
    story("US-10", "Review activity", "Medium", "registered user", "to see what happened to my account",
          "I notice anything unexpected.", "Sign-ins, failures and file events are listed."),
    story("US-11", "Lock when away", "Medium", "registered user", "the vault to lock when I stop using it",
          "others cannot use my open session.", "After 15 idle minutes, sign-in is required."),
    story("US-12", "Understand the design", "Low", "visitor or evaluator", "to see each step run in my browser",
          "I can judge the security claims.",
          "Each step runs live and offers one clear next action."),
]

# ---------------------------------------------------------------- 5. testing

TEST_PLAN = [
    ["Objective", "Show that the functional requirements work and that the security boundaries hold."],
    ["Scope", "Browser cryptography and utilities, the API with its authorization rules, and the main user flows."],
    ["Levels", "Unit tests (Vitest) for browser modules.\vAPI tests (pytest) against a temporary database.\v"
               "System tests in a browser against both running services."],
    ["Tools", "Vitest, ESLint and the Vite build; pytest with the FastAPI test client; GitHub Actions workflow."],
    ["Environment", "Windows, Node.js, Python, SQLite, a Chromium-based browser."],
    ["Entry criteria", "The code builds and both services start."],
    ["Exit criteria", "All automated tests pass and every system test case passes."],
    ["Not covered", "Automated browser tests, PostgreSQL, load testing and independent security review."],
]

DEFECTS = [
    ["Upload fetched the owner's public key from the server", "A dishonest server could substitute its own key",
     "Key derived from the private key in the browser"],
    ["Sign-out waited for the server", "Keys stayed in memory if the call failed", "Keys are always dropped"],
    ["Times sent without a time zone", "Upload times shifted by the local offset", "Stored and sent as UTC"],
    ["Sharing downloaded the whole file", "Wasted bandwidth and memory", "Only the envelope is read"],
    ["Retry reloaded the page", "The user was signed out", "Only the request is retried"],
    ["Uploads read into server memory", "Large requests consumed memory", "Early size check and chunked copy"],
    ["Demonstration and homepage sample simulated steps", "Values shown were not computed", "Both now run for real"],
    ["Pages broke on phones and tablets", "Names crushed, buttons off screen, words split",
     "Layout rules fixed and checked by screen width"],
    ["Later demonstration steps needed earlier ones", "A visitor reached a dead end",
     "Each step prepares what it needs"],
    ["Slow cryptography tests could time out", "A test failed at random on a busy machine", "Longer limit set"],
]

SUITES = {
    "api/client.test.js": "Expired tokens lock the vault",
    "crypto/crypto.test.js": "Key derivation, key wrapping, file encryption, sharing, tamper rejection",
    "crypto/cryptoUtils.test.js": "Random salts and IVs, packing and encoding",
    "crypto/keyManagement.test.js": "Key pairs; wrong or damaged wrapped keys rejected",
    "crypto/passwordChange.test.js": "New password opens the same keys; wrong password refused",
    "crypto/rotation.test.js": "Re-encryption keeps readers and retires the old key",
    "demo/demoCrypto.test.js": "The demonstration's derivation, sharing and tamper steps",
    "demo/demoGuide.test.js": "The demonstration's step guidance and file previews",
    "services/fileService.test.js": "Uploads stay multipart",
    "services/keyPins.test.js": "Fingerprints; new, matching and changed keys",
    "utils/activity.test.js": "Activity sentences",
    "utils/formatters.test.js": "Sizes, dates, initials and file extensions",
    "utils/idleTimer.test.js": "Locking after inactivity and sleep",
    "utils/validators.test.js": "Email and password rules",
    "tests/test_api.py": "Accounts, files, sharing, authorization, rotation, activity and limits",
}

PEER_SCENARIOS = [
    ["PT-01", "Register two accounts and sign in to each.", "Both reach the dashboard."],
    ["PT-02", "Upload a file as the first user and download it.", "Same name and content."],
    ["PT-03", "Share it with the second user after comparing fingerprints.", "Fingerprints match; recipient can "
                                                                          "download."],
    ["PT-04", "Revoke the second user.", "File disappears for them; owner can still open it."],
    ["PT-05", "Change the password and sign in again.", "Only the new password works."],
    ["PT-06", "In the demonstration, open the file, then damage it and try again.",
     "The first attempt opens; the second is refused."],
]

# ---------------------------------------------------------------- screenshots

SCREENSHOTS = [
    ("landing", "Homepage"), ("landing-sandbox", "Homepage sample: what the server receives"),
    ("sign-in", "Sign-in"), ("dashboard", "Dashboard"),
    ("files", "Files and upload area"), ("file-details", "File details"),
    ("share", "Share window with the recipient's key fingerprint"), ("shared-with-me", "Recipient's shared files"),
    ("activity", "Activity log"), ("settings", "Settings: key fingerprint and password change"),
    ("demo-keys", "Demonstration: key derivation"), ("demo-encrypt", "Demonstration: locking a file"),
    ("demo-share", "Demonstration: sharing"),
    ("demo-tamper", "Demonstration: tampered file rejected"),
]
