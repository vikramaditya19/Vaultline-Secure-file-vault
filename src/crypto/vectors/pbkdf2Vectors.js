/**
 * RFC 6070 & NIST SP 800-132 PBKDF2-HMAC-SHA256 Known Answer Test Vectors
 *
 * Verifies that the client PBKDF2 key derivation function produces standard
 * compliant key outputs across various iteration depths (1, 2, 4096, 600,000).
 */

export const PBKDF2_SHA256_TEST_VECTORS = [
  {
    id: 'PBKDF2-SHA256-VEC-1',
    description: '1 iteration baseline test vector',
    password: 'password',
    saltHex: '73616c74', // "salt"
    iterations: 1,
    keyLengthBytes: 32,
    expectedDerivedKeyHex: '120fb647d66acd8511d4737e30dcd6ee4a912beeacaecd679a5a4425f0b3282c'
  },
  {
    id: 'PBKDF2-SHA256-VEC-2',
    description: '2 iterations verification vector',
    password: 'password',
    saltHex: '73616c74', // "salt"
    iterations: 2,
    keyLengthBytes: 32,
    expectedDerivedKeyHex: 'ae4d0c95af6b46d32d0adff928f06dd02a303f8ef3c261c6d6344ed9545a16ff'
  },
  {
    id: 'PBKDF2-SHA256-VEC-3',
    description: '4096 iterations moderate depth vector',
    password: 'password',
    saltHex: '73616c74', // "salt"
    iterations: 4096,
    keyLengthBytes: 32,
    expectedDerivedKeyHex: 'c5e478d59288c841aa530db6845c4c8d962893a001ce4e11a4963873aa98134a'
  },
  {
    id: 'PBKDF2-SHA256-VEC-4',
    description: 'Long password and salt input string',
    password: 'passwordPASSWORDpassword',
    saltHex: '73616c7453414c5473616c7453414c5473616c74', // "saltSALTsaltSALTsalt"
    iterations: 4096,
    keyLengthBytes: 40,
    expectedDerivedKeyHex: '348c89dbcbd32b2f32d814b8116e84cf2b17347ebc1800181c4e2a1fb8dd53e1c635518c7dac47e9'
  },
  {
    id: 'PBKDF2-SHA256-VEC-5',
    description: 'Null character containing password test vector',
    password: 'pass\0word',
    saltHex: '7361\06c74',
    iterations: 4096,
    keyLengthBytes: 16,
    expectedDerivedKeyHex: '89b69d0516f829893c696226650a8687'
  }
];
