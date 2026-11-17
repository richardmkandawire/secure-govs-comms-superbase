/**
 * End-to-end messaging helper.
 *
 * Supports two encryption modes:
 *
 * 1. Device keys (v1): establish a per-browser RSA identity and wrap the shared
 *    AES key with each participant's public key. The phrase used here protects
 *    only *your own* private key on *your* device — it is never shared.
 * 2. Shared passphrase (v2): derive an AES key from a phrase both people type.
 *    The phrase is chosen by the sender and passed to the recipient out of
 *    band, so no key setup is required on either side.
 */
import { api } from "../pages/apiClient";
import {
    decryptAES,
    decryptMessage,
    encryptAES,
    encryptMessage,
    generateAESKey,
    generateRSAKeyPair,
    retrievePrivateKey,
    storePrivateKey,
} from "./encryption";

const PUBLIC_KEY_STORE = "e2e_public_key";
const KEY_ID_STORE = "e2e_key_id";
const WRAPPED_PRIVATE_STORE = "encrypted_private_key";

const PASSPHRASE_MIN_LENGTH = 8;
const PASSPHRASE_ITERATIONS = 250000;

let cachedPrivateKey = null;

export function isSupported() {
    return typeof window !== "undefined" && !!window.crypto?.subtle;
}

export function hasStoredKey() {
    return !!localStorage.getItem(WRAPPED_PRIVATE_STORE);
}

export function isUnlocked() {
    return !!cachedPrivateKey;
}

export function forgetIdentity() {
    cachedPrivateKey = null;
    localStorage.removeItem(WRAPPED_PRIVATE_STORE);
    localStorage.removeItem(PUBLIC_KEY_STORE);
    localStorage.removeItem(KEY_ID_STORE);
}

/** Create a fresh identity, register the public half and keep the private half local. */
export async function setupIdentity() {
    const passphrase = window.prompt(
        "Choose a passphrase to protect your encryption key on this device.\n" +
        "You will need it to read secure messages here. It never leaves your browser."
    );
    if (!passphrase) return null;

    const { publicKey, privateKey, keyId } = await generateRSAKeyPair();
    await storePrivateKey(privateKey, passphrase);
    try {
        await api("/auth/encryption/keys/", {
            method: "POST",
            body: { key_type: "rsa_public", key_data: publicKey, key_id: keyId },
        });
    } catch (error) {
        localStorage.removeItem(WRAPPED_PRIVATE_STORE);
        throw error;
    }

    localStorage.setItem(PUBLIC_KEY_STORE, publicKey);
    localStorage.setItem(KEY_ID_STORE, keyId);
    cachedPrivateKey = privateKey;
    return { publicKey, keyId };
}

/** Decrypt the locally stored private key with the user's passphrase. */
export async function unlockIdentity() {
    if (cachedPrivateKey) return cachedPrivateKey;
    const stored = localStorage.getItem(WRAPPED_PRIVATE_STORE);
    if (!stored) return null;

    const passphrase = window.prompt("Enter your encryption passphrase to read secure messages.");
    if (!passphrase) return null;

    try {
        cachedPrivateKey = await retrievePrivateKey(passphrase);
        return cachedPrivateKey;
    } catch {
        window.alert("That passphrase did not unlock your key.");
        return null;
    }
}

/** Make sure an identity exists and is unlocked; returns the public key PEM. */
export async function ensureIdentity() {
    if (!hasStoredKey()) {
        const created = await setupIdentity();
        return created?.publicKey || null;
    }
    if (!localStorage.getItem(PUBLIC_KEY_STORE)) {
        const reset = window.confirm(
            "Encryption setup was interrupted on this browser. Reset the incomplete key and try again? " +
            "Messages encrypted to the old key may become unreadable."
        );
        if (!reset) return null;
        localStorage.removeItem(WRAPPED_PRIVATE_STORE);
        localStorage.removeItem(KEY_ID_STORE);
        return ensureIdentity();
    }
    const privateKey = await unlockIdentity();
    if (!privateKey) return null;
    return localStorage.getItem(PUBLIC_KEY_STORE);
}

/** Fetch all active public encryption keys for a user. */
export async function fetchPublicKeys(userId) {
    try {
        const data = await api(`/auth/encryption/keys/${userId}/public/`);
        if (Array.isArray(data?.keys)) return data.keys;
        return data?.key_data ? [{ key_id: data.key_id, key_data: data.key_data }] : [];
    } catch (error) {
        if (error.status === 404) return [];
        throw error;
    }
}

function pemFromPrivate() {
    return cachedPrivateKey;
}

/**
 * Encrypt `text` for every participant (including the sender).
 * Returns a JSON string for `encrypted_payload`, or null when a key is missing.
 */
export async function buildEncryptedPayload(text, participantIds, meId) {
    const ownKeys = await api("/auth/encryption/keys/");
    const localKeyId = publicKeyId();
    if (!localKeyId || !ownKeys.some((key) => key.key_id === localKeyId)) {
        throw new Error("This device's encryption key has been revoked. Set up a new encryption identity.");
    }
    const aesKey = await generateAESKey();
    const ct = await encryptAES(text, aesKey);

    // Ensure sender is always in recipient keys so they can read their own message
    const allRecipientIds = Array.from(new Set([...(participantIds || []), meId])).filter(Boolean);

    const keys = {};
    for (const id of allRecipientIds) {
        const recipientKeys = String(id) === String(meId)
            ? ownKeys
            : await fetchPublicKeys(id);
        if (!recipientKeys.length) {
            console.warn(`[E2E] Missing public key for recipient ID ${id}`);
            return null;
        }
        keys[String(id)] = {};
        for (const key of recipientKeys) {
            keys[String(id)][key.key_id] = await encryptMessage(aesKey, key.key_data);
        }
    }

    return JSON.stringify({ v: 1, alg: "AES-GCM/RSA-OAEP", ct, keys });
}

/** Decrypt an `encrypted_payload` for the current user, or null on failure. */
export async function readEncryptedPayload(payload, meId) {
    const privateKey = pemFromPrivate();
    if (!privateKey || !payload) return null;
    try {
        const parsed = JSON.parse(payload);
        if (!parsed || !parsed.keys || !parsed.ct) return null;
        const recipientKeys = parsed.keys[meId] ?? parsed.keys[String(meId)] ?? parsed.keys[Number(meId)];
        const wrapped = typeof recipientKeys === "string"
            ? recipientKeys
            : recipientKeys?.[publicKeyId()];
        if (!wrapped) {
            console.warn(`[E2E] Message was not encrypted for user ID ${meId}`);
            return null;
        }
        const aesKey = await decryptMessage(wrapped, privateKey);
        return await decryptAES(parsed.ct, aesKey);
    } catch (err) {
        console.error("[E2E] Failed to decrypt message payload:", err);
        return null;
    }
}

export function publicKeyId() {
    return localStorage.getItem(KEY_ID_STORE);
}

/* ------------------------------------------------------------------
 * Shared-passphrase payloads (v2)
 *
 * The sender picks a phrase and tells the recipient out of band. The same
 * phrase derives the same AES-GCM key on both machines, so the recipient can
 * read the message without registering a key pair. Nothing but ciphertext
 * ever reaches the server, and the phrase is never stored or transmitted.
 * ------------------------------------------------------------------ */

export { PASSPHRASE_MIN_LENGTH };

function toBase64(buffer) {
    const bytes = new Uint8Array(buffer);
    let binary = "";
    for (let i = 0; i < bytes.length; i++) binary += String.fromCharCode(bytes[i]);
    return btoa(binary);
}

function fromBase64(value) {
    return Uint8Array.from(atob(value), (c) => c.charCodeAt(0));
}

/** True when a stored payload was produced by a shared passphrase. */
export function isPassphrasePayload(payload) {
    if (!payload) return false;
    try {
        const parsed = JSON.parse(payload);
        return parsed?.v === 2 && parsed?.mode === "passphrase";
    } catch {
        return false;
    }
}

async function derivePassphraseKey(phrase, salt) {
    const material = await window.crypto.subtle.importKey(
        "raw",
        new TextEncoder().encode(phrase),
        { name: "PBKDF2" },
        false,
        ["deriveKey"]
    );
    return window.crypto.subtle.deriveKey(
        { name: "PBKDF2", salt, iterations: PASSPHRASE_ITERATIONS, hash: "SHA-256" },
        material,
        { name: "AES-GCM", length: 256 },
        false,
        ["encrypt", "decrypt"]
    );
}

/** Encrypt `text` with a phrase both participants know. Returns the payload JSON. */
export async function buildPassphrasePayload(text, phrase) {
    if (typeof phrase !== "string" || phrase.length < PASSPHRASE_MIN_LENGTH) {
        throw new Error(`The shared phrase must be at least ${PASSPHRASE_MIN_LENGTH} characters.`);
    }
    const salt = window.crypto.getRandomValues(new Uint8Array(16));
    const iv = window.crypto.getRandomValues(new Uint8Array(12));
    const key = await derivePassphraseKey(phrase, salt);
    const ciphertext = await window.crypto.subtle.encrypt(
        { name: "AES-GCM", iv },
        key,
        new TextEncoder().encode(text)
    );

    return JSON.stringify({
        v: 2,
        mode: "passphrase",
        alg: "AES-GCM",
        kdf: "PBKDF2-SHA256",
        iterations: PASSPHRASE_ITERATIONS,
        salt: toBase64(salt),
        iv: toBase64(iv),
        ct: toBase64(ciphertext),
    });
}

/** Decrypt a v2 payload with `phrase`. Returns the plaintext, or null on a wrong phrase. */
export async function readPassphrasePayload(payload, phrase) {
    if (!payload || typeof phrase !== "string" || !phrase) return null;
    try {
        const parsed = JSON.parse(payload);
        if (parsed?.v !== 2 || parsed?.mode !== "passphrase") return null;
        if (!parsed.salt || !parsed.iv || !parsed.ct) return null;
        const key = await derivePassphraseKey(phrase, fromBase64(parsed.salt));
        const plain = await window.crypto.subtle.decrypt(
            { name: "AES-GCM", iv: fromBase64(parsed.iv) },
            key,
            fromBase64(parsed.ct)
        );
        return new TextDecoder().decode(plain);
    } catch {
        // AES-GCM authentication failure means the phrase was wrong.
        return null;
    }
}
