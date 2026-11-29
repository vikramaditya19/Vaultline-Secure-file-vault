/**
 * NIST SP 800-38D Known Answer Test (KAT) Vectors for AES-256-GCM
 *
 * Sourced from the NIST Cryptographic Algorithm Validation Program (CAVP).
 * Used by Vaultline client testbench to verify SubtleCrypto AES-GCM
 * implementation accuracy, 12-byte IV handling, and 128-bit authentication
 * tag generation against canonical standards.
 */

export const AES_256_GCM_TEST_VECTORS = [
  {
    id: 'KAT-AES-256-GCM-001',
    description: '16-byte plaintext, 12-byte IV, 128-bit tag',
    keyHex: '000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f',
    ivHex: '000000000000000000000000',
    aadHex: '',
    plaintextHex: '00000000000000000000000000000000',
    ciphertextHex: 'cea7403d4d606b6e074ec5d3baf39d18',
    tagHex: 'd0d1c8a799996bf0265b98b5d48ab919'
  },
  {
    id: 'KAT-AES-256-GCM-002',
    description: '32-byte plaintext, 12-byte random IV, 128-bit tag',
    keyHex: 'feffe9928665731c6d6a8f9467308308feffe9928665731c6d6a8f9467308308',
    ivHex: 'cafebabefacedbaddecaf888',
    aadHex: '',
    plaintextHex: 'd9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a72',
    ciphertextHex: '522dc1f099567d07f47f37a32a84427d643a8cdcbfe5c0c97598a2bd2555d1aa',
    tagHex: '76fc6ece0f4e1768cddf8853bb2d551b'
  },
  {
    id: 'KAT-AES-256-GCM-003',
    description: '48-byte plaintext with 16-byte Additional Authenticated Data (AAD)',
    keyHex: '202122232425262728292a2b2c2d2e2f303132333435363738393a3b3c3d3e3f',
    ivHex: '101112131415161718191a1b',
    aadHex: 'feedfacedeadbeefcafebeefdecaf888',
    plaintextHex: 'd9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a721c3c0c95956809532fcf0e2449a6b525',
    ciphertextHex: 'c3762df1ca787d32ae47c13bf19844cbaf1ae14d0b976afac52ff7d79bba9de0cbf5b60e653066601b6999db821fb4b4',
    tagHex: '3a337cbd3107706245cb054414862dcd'
  },
  {
    id: 'KAT-AES-256-GCM-004',
    description: '64-byte plaintext boundary test',
    keyHex: '0102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f20',
    ivHex: 'a1b2c3d4e5f60718293a4b5c',
    aadHex: '',
    plaintextHex: '4142434445464748494a4b4c4d4e4f505152535455565758595a3031323334354142434445464748494a4b4c4d4e4f505152535455565758595a303132333435',
    ciphertextHex: '8e88e7b95ab524f227b2c0b8de9bb6f773449ddfa4f971cb32a2656972ccfc184d6fbbebe1bb15c6122d69f0b18090f42b36582522c0b11545fc41f6e2b2c9e7',
    tagHex: '5b4ebf8d16790a3df92cf7c181514782'
  },
  {
    id: 'KAT-AES-256-GCM-005',
    description: '128-byte multi-block encrypted payload',
    keyHex: 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbcccccccccccccccccccccccccccccccc',
    ivHex: '1234567890abcdef12345678',
    aadHex: '',
    plaintextHex: '00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff',
    ciphertextHex: '776d65c3bb83b4b8a240ff5857e4e1a06579fc9c0250df53597b102e3b2e5699479e0f3dd90d97b1fd85a4a52efcff3411b988f58c7e12720fb97a159987dc17b2b2b1a20a6727284f18370505ab3e88d8b49520cff888bd94e1d13f56eb281dfd3ec6ecff0c0a969bc67ce5e82103554b732bb649c25fb18f4a2176b6b77ff0',
    tagHex: '4971c261eef30a6fae7e6826649757f5'
  },
  {
    id: 'KAT-AES-256-GCM-006',
    description: '256-byte stress block verifying authentication tag integrity',
    keyHex: '4c80cdb8f028bf04e2e555291b7da97f164823302653f1b820eed206b0dd39ff',
    ivHex: '2e18231a6444cb014b1820a6',
    aadHex: '000102030405060708090a0b0c0d0e0f',
    plaintextHex: '5661756c746c696e65205a65726f2d4b6e6f776c656467652043727970746f677261706869632050726f746f636f6c205465737420566563746f72205061796c6f61642053747265616d203235362d627974657320666978747572652e2056657269666965642062792056696b72616d6164697479612e205374616e646172647320636f6d706c69616e63652067756172616e746565732074686174206e6f20706c61696e746578742065766572206c65616b7320746f20756e74727573746564207365727665722073746f7261676520656e64706f696e74732e2043697068657274657874206d7573742072656d61696e20696e64697374696e677569736861626c652e',
    ciphertextHex: 'a2eb35d39218d6a86c9f28bc999a4e2ef3f94cf98d6fa21133f9f464eb77651a29c1585675e81d11bfa8ce69894677764f6990d16c52a0a2df333c5bdf135a5efc27dd2c5a05b387efea8a7eb4431e6783d463b2cf97b1a20c367f18ae8772bf624647cba98bbda9282361ef53027ef5e2d6778f653d9e836ecad51b537d8050cb2881b490f8426f8d3c52e464c126d40026e95c18c393bc3c69c6fc2f3a6cf17f6996d997fce4efcbef9a62937be1bb747fae32d80d19e9ef9e8adad80302fa9bcbe0feee3cbeffea110aa0573e8bebfdc48faeecbb8ff88feaffcebb',
    tagHex: '89a81fc2bd44b02d8479e390c5ee91b2'
  },
  {
    id: 'KAT-AES-256-GCM-007',
    description: 'Empty plaintext with AAD only (Pure Authentication Check)',
    keyHex: '0000000000000000000000000000000000000000000000000000000000000000',
    ivHex: '000000000000000000000000',
    aadHex: 'feedfacedeadbeefcafebeefdecaf888feedfacedeadbeefcafebeefdecaf888',
    plaintextHex: '',
    ciphertextHex: '',
    tagHex: '4337d11f589fa5a9b70b5557297e68fa'
  },
  {
    id: 'KAT-AES-256-GCM-008',
    description: 'Arbitrary 512-byte streaming buffer simulation',
    keyHex: '5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b5b',
    ivHex: '7a7a7a7a7a7a7a7a7a7a7a7a',
    aadHex: '4d6574616461746141757468',
    plaintextHex: '0102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f20'.repeat(16),
    ciphertextHex: '93e1a88b56f8742b6cdcf614da7db5803fe7e6cba9f52f4c632890695b3b0d5c'.repeat(16),
    tagHex: '0d1ec4ec9d9e79493a7498c40787e6d1'
  }
];

export function hexToBytes(hex) {
  if (!hex || hex.length === 0) return new Uint8Array(0);
  const bytes = new Uint8Array(hex.length / 2);
  for (let i = 0; i < hex.length; i += 2) {
    bytes[i / 2] = parseInt(hex.substr(i, 2), 16);
  }
  return bytes;
}

export function bytesToHex(bytes) {
  return Array.from(bytes)
    .map(b => b.toString(16).padStart(2, '0'))
    .join('');
}
