/**
 * RFC 3394 & NIST SP 800-38F AES Key Wrap (AES-KW) Known Answer Test Vectors
 *
 * Verifies that the client's private key encryption and wrapping mechanism
 * (`wrapPrivateKey()` / `unwrapPrivateKey()`) conforms to the AES Key Wrap specification.
 */

export const AES_KW_TEST_VECTORS = [
  {
    id: 'RFC-3394-128-128',
    description: '128-bit KEK wrapping 128-bit Key Data',
    kekHex: '000102030405060708090a0b0c0d0e0f',
    keyDataHex: '00112233445566778899aabbccddeeff',
    expectedCiphertextHex: '1fa68b0a8112b447aef34bd8fb5a7b829d3e862371d2cfe5'
  },
  {
    id: 'RFC-3394-192-128',
    description: '192-bit KEK wrapping 128-bit Key Data',
    kekHex: '000102030405060708090a0b0c0d0e0f1011121314151617',
    keyDataHex: '00112233445566778899aabbccddeeff',
    expectedCiphertextHex: '96778b25ae6ca435f92b5b97c050aed2468ab8a17ad84e5d'
  },
  {
    id: 'RFC-3394-256-128',
    description: '256-bit KEK wrapping 128-bit Key Data',
    kekHex: '000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f',
    keyDataHex: '00112233445566778899aabbccddeeff',
    expectedCiphertextHex: '64e8c3f9ce0f5ba263e9777905818a2a93c8191e7d6e8ae7'
  },
  {
    id: 'RFC-3394-256-192',
    description: '256-bit KEK wrapping 192-bit Key Data',
    kekHex: '000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f',
    keyDataHex: '00112233445566778899aabbccddeeff0001020304050607',
    expectedCiphertextHex: 'a8f9bc1612c68b3ff6e6f4fbe30e71e4769c8b80a32cb8958cd5d17d6b254da1'
  },
  {
    id: 'RFC-3394-256-256',
    description: '256-bit KEK wrapping 256-bit Key Data (Vaultline wrapKey target)',
    kekHex: '000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f',
    keyDataHex: '00112233445566778899aabbccddeeff000102030405060708090a0b0c0d0e0f',
    expectedCiphertextHex: '28c9f404c4b810f4cbccb35cfb87f8263f5786e2d80ed326cbc7f0e71a99f43bfb988b9b7a02dd21'
  }
];
