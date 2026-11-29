/**
 * RFC 5869 Known Answer Test (KAT) Vectors for HKDF-SHA256
 *
 * Verifies that the client's HKDF subkey split mechanism (deriving `authProof`
 * and `wrapKey` from a single PBKDF2 Master Derived Key) conforms precisely
 * to standard IETF RFC 5869 specifications.
 */

export const HKDF_SHA256_TEST_VECTORS = [
  {
    id: 'RFC-5869-CASE-1',
    description: 'RFC 5869 Test Case 1: Basic Extract and Expand with SHA-256',
    hash: 'SHA-256',
    ikmHex: '0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b',
    saltHex: '000102030405060708090a0b0c',
    infoHex: 'f0f1f2f3f4f5f6f7f8f9',
    length: 42,
    prkHex: '077709362c2e32df0ddc3f0dc47bba6390b6c73bb50f9c3122ec844ad609bda7',
    okmHex: '3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865'
  },
  {
    id: 'RFC-5869-CASE-2',
    description: 'RFC 5869 Test Case 2: Test with longer inputs and outputs (L=82)',
    hash: 'SHA-256',
    ikmHex: '000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f202122232425262728292a2b2c2d2e2f303132333435363738393a3b3c3d3e3f404142434445464748494a4b4c4d4e4f',
    saltHex: '606162636465666768696a6b6c6d6e6f707172737475767778797a7b7c7d7e7f808182838485868788898a8b8c8d8e8f909192939495969798999a9b9c9d9e9fa0a1a2a3a4a5a6a7a8a9aaabacadaeaf',
    infoHex: 'b0b1b2b3b4b5b6b7b8b9babbbcbdbebfc0c1c2c3c4c5c6c7c8c9cacbcccdcecfd0d1d2d3d4d5d6d7d8d9dadbdcdddedfe0e1e2e3e4e5e6e7e8e9eaebecedeeeff0f1f2f3f4f5f6f7f8f9fafbfcfdfeff',
    length: 82,
    prkHex: '06a6b88c5853361a06104c9ceb35b45cef760014904671014a193f40c15fc244',
    okmHex: 'b11e398dc80327a1c8e7f78c596a49344f012eda2315157099dac48e50a6a57aec58d9c081555a3f749f3c8e222e56415252974b49ab71374b0c10a510f64f426ec152f3d1c1fb412ebd4dc7d4c17c049b7a050a51e282d4'
  },
  {
    id: 'RFC-5869-CASE-3',
    description: 'RFC 5869 Test Case 3: Test with zero-length salt and info',
    hash: 'SHA-256',
    ikmHex: '0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b0b',
    saltHex: '',
    infoHex: '',
    length: 42,
    prkHex: '19ef24a32c717b167f33a91d6f648bdf96596776afdb6377ac434c1c293ccb04',
    okmHex: '8da4e775a563c18f715f802a063c5a31b8a11f5c5ee1879ec3454e5f3c738d2d9d201395faa4b61a96c8'
  },
  {
    id: 'VAULTLINE-HKDF-SUBKEY-001',
    description: 'Vaultline production subkey split test vector (info: auth-proof)',
    hash: 'SHA-256',
    ikmHex: '546869734973413332427974654d61737465724b6579466f7254657374696e67',
    saltHex: 'a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5',
    infoHex: '7661756c746c696e652d617574682d70726f6f662d7631',
    length: 32,
    prkHex: '4a6b2803b9b46e3d23a1a5b82143faee60e1d13dbb342fa7918a0026e632b848',
    okmHex: '9424ea4b1da98864d47d4e3cb3956973ba8681d6f634bc3d67fc1ff59a0f5a70'
  },
  {
    id: 'VAULTLINE-HKDF-SUBKEY-002',
    description: 'Vaultline production subkey split test vector (info: private-key-wrap)',
    hash: 'SHA-256',
    ikmHex: '546869734973413332427974654d61737465724b6579466f7254657374696e67',
    saltHex: 'a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5',
    infoHex: '7661756c746c696e652d707269766174652d6b65792d777261702d7631',
    length: 32,
    prkHex: '4a6b2803b9b46e3d23a1a5b82143faee60e1d13dbb342fa7918a0026e632b848',
    okmHex: 'bf5d4e1ac142079c6adbc2e92c68434a9fe0ad7e06a738bf544f128bc1731671'
  }
];
