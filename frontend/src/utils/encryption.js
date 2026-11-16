/**
 * Web Crypto API utilities for End-to-End Encryption
 * Uses RSA-OAEP for asymmetric encryption and AES-GCM for symmetric encryption
 */

// Helpers for binary <-> base64 conversion that are safe for arbitrary buffer sizes
export function bufferToBase64(buffer) {
  const bytes = new Uint8Array(buffer);
  let binary = "";
  for (let i = 0; i < bytes.byteLength; i++) {
    binary += String.fromCharCode(bytes[i]);
  }
  return btoa(binary);
}

export function base64ToBuffer(b64) {
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
  }
  return bytes;
}

// Generate RSA key pair for E2E encryption
export async function generateRSAKeyPair() {
  const keyPair = await window.crypto.subtle.generateKey(
    {
      name: "RSA-OAEP",
      modulusLength: 2048,
      publicExponent: new Uint8Array([1, 0, 1]),
      hash: "SHA-256",
    },
    true,
    ["encrypt", "decrypt"]
  );

  // Export keys to PEM format
  const publicKeyPem = await exportKeyToPem(keyPair.publicKey);
  const privateKeyPem = await exportKeyToPem(keyPair.privateKey);

  // Generate key ID (fingerprint)
  const keyId = await generateKeyId(publicKeyPem);

  return {
    publicKey: publicKeyPem,
    privateKey: privateKeyPem,
    keyId,
  };
}

// Export CryptoKey to PEM format
async function exportKeyToPem(key) {
  const exported = await window.crypto.subtle.exportKey(
    key.type === "public" ? "spki" : "pkcs8",
    key
  );
  const exportedAsBase64 = bufferToBase64(exported);
  const pemHeader = key.type === "public" ? "-----BEGIN PUBLIC KEY-----" : "-----BEGIN PRIVATE KEY-----";
  const pemFooter = key.type === "public" ? "-----END PUBLIC KEY-----" : "-----END PRIVATE KEY-----";
  return `${pemHeader}\n${exportedAsBase64.match(/.{1,64}/g).join("\n")}\n${pemFooter}`;
}

// Import PEM to CryptoKey
async function importPemToKey(pem, keyType) {
  if (!pem || typeof pem !== "string") {
    throw new Error(`Invalid PEM provided for ${keyType} key`);
  }
  // Strip PEM headers, footers, whitespace, newlines, and carriage returns safely
  const pemContents = pem
    .replace(/-----BEGIN [^-]+-----/g, "")
    .replace(/-----END [^-]+-----/g, "")
    .replace(/\s+/g, "");

  const binaryDer = base64ToBuffer(pemContents);

  return window.crypto.subtle.importKey(
    keyType === "public" ? "spki" : "pkcs8",
    binaryDer.buffer,
    {
      name: "RSA-OAEP",
      hash: "SHA-256",
    },
    true,
    [keyType === "public" ? "encrypt" : "decrypt"]
  );
}

// Generate key ID (SHA-256 hash of public key)
async function generateKeyId(publicKeyPem) {
  const encoder = new TextEncoder();
  const data = encoder.encode(publicKeyPem);
  const hashBuffer = await window.crypto.subtle.digest("SHA-256", data);
  const hashArray = Array.from(new Uint8Array(hashBuffer));
  return hashArray.map(b => b.toString(16).padStart(2, "0")).join("");
}

// Encrypt message with recipient's public key
export async function encryptMessage(message, recipientPublicKeyPem) {
  const publicKey = await importPemToKey(recipientPublicKeyPem, "public");
  const encoder = new TextEncoder();
  const encoded = encoder.encode(message);
  const encrypted = await window.crypto.subtle.encrypt(
    {
      name: "RSA-OAEP",
    },
    publicKey,
    encoded
  );
  return bufferToBase64(encrypted);
}

// Decrypt message with private key
export async function decryptMessage(encryptedBase64, privateKeyPem) {
  const privateKey = await importPemToKey(privateKeyPem, "private");
  const encrypted = base64ToBuffer(encryptedBase64);
  const decrypted = await window.crypto.subtle.decrypt(
    {
      name: "RSA-OAEP",
    },
    privateKey,
    encrypted
  );
  const decoder = new TextDecoder();
  return decoder.decode(decrypted);
}

// Generate AES key for symmetric encryption (for group conversations)
export async function generateAESKey() {
  const key = await window.crypto.subtle.generateKey(
    {
      name: "AES-GCM",
      length: 256,
    },
    true,
    ["encrypt", "decrypt"]
  );
  const exported = await window.crypto.subtle.exportKey("raw", key);
  return bufferToBase64(exported);
}

// Encrypt with AES key
export async function encryptAES(message, aesKeyBase64) {
  const keyData = base64ToBuffer(aesKeyBase64);
  const key = await window.crypto.subtle.importKey(
    "raw",
    keyData,
    { name: "AES-GCM" },
    false,
    ["encrypt"]
  );
  const encoder = new TextEncoder();
  const encoded = encoder.encode(message);
  const iv = window.crypto.getRandomValues(new Uint8Array(12));
  const encrypted = await window.crypto.subtle.encrypt(
    {
      name: "AES-GCM",
      iv,
    },
    key,
    encoded
  );
  const combined = new Uint8Array(iv.length + encrypted.byteLength);
  combined.set(iv);
  combined.set(new Uint8Array(encrypted), iv.length);
  return bufferToBase64(combined);
}

// Decrypt with AES key
export async function decryptAES(encryptedBase64, aesKeyBase64) {
  const keyData = base64ToBuffer(aesKeyBase64);
  const key = await window.crypto.subtle.importKey(
    "raw",
    keyData,
    { name: "AES-GCM" },
    false,
    ["decrypt"]
  );
  const combined = base64ToBuffer(encryptedBase64);
  const iv = combined.slice(0, 12);
  const encrypted = combined.slice(12);
  const decrypted = await window.crypto.subtle.decrypt(
    {
      name: "AES-GCM",
      iv,
    },
    key,
    encrypted
  );
  const decoder = new TextDecoder();
  return decoder.decode(decrypted);
}

// Store private key in localStorage (encrypted with user's password)
export async function storePrivateKey(privateKeyPem, password) {
  const encoder = new TextEncoder();
  const data = encoder.encode(privateKeyPem);
  const passwordData = encoder.encode(password);
  const passwordKey = await window.crypto.subtle.importKey(
    "raw",
    passwordData,
    { name: "PBKDF2" },
    false,
    ["deriveKey"]
  );
  const aesKey = await window.crypto.subtle.deriveKey(
    {
      name: "PBKDF2",
      salt: encoder.encode("secure-comm-salt"),
      iterations: 100000,
      hash: "SHA-256",
    },
    passwordKey,
    { name: "AES-GCM", length: 256 },
    false,
    ["encrypt"]
  );
  const iv = window.crypto.getRandomValues(new Uint8Array(12));
  const encrypted = await window.crypto.subtle.encrypt(
    { name: "AES-GCM", iv },
    aesKey,
    data
  );
  const combined = new Uint8Array(iv.length + encrypted.byteLength);
  combined.set(iv);
  combined.set(new Uint8Array(encrypted), iv.length);
  localStorage.setItem("encrypted_private_key", bufferToBase64(combined));
}

// Retrieve and decrypt private key from localStorage
export async function retrievePrivateKey(password) {
  const encrypted = localStorage.getItem("encrypted_private_key");
  if (!encrypted) return null;

  const combined = base64ToBuffer(encrypted);
  const iv = combined.slice(0, 12);
  const encryptedData = combined.slice(12);
  const encoder = new TextEncoder();
  const passwordData = encoder.encode(password);

  const passwordKey = await window.crypto.subtle.importKey(
    "raw",
    passwordData,
    { name: "PBKDF2" },
    false,
    ["deriveKey"]
  );
  const aesKey = await window.crypto.subtle.deriveKey(
    {
      name: "PBKDF2",
      salt: encoder.encode("secure-comm-salt"),
      iterations: 100000,
      hash: "SHA-256",
    },
    passwordKey,
    { name: "AES-GCM", length: 256 },
    false,
    ["decrypt"]
  );
  const decrypted = await window.crypto.subtle.decrypt(
    { name: "AES-GCM", iv },
    aesKey,
    encryptedData
  );
  const decoder = new TextDecoder();
  return decoder.decode(decrypted);
}
