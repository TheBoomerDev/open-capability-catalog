---
name: set-up-a-wireless-device
description: "Chooses between Bluetooth Low Energy, Wi-Fi and others for a device, and designs how it receives the network key, pairs, reconnects, saves battery and is tested for range. Use it for BLE, GATT, provisioning, pairing, SoftAP, ESP32, nRF52, advertising interval, RSSI or a connected product that customers cannot set up."
---

# Set up Bluetooth or Wi-Fi on a device

Two things are decided before any code: what the link carries and **who will set it up**. A good part of the returns of connected products come from the second.

## 1. The radio

| Need | Usual choice |
|---|---|
| A phone nearby, few data, a button cell for months | Bluetooth Low Energy |
| Straight to the internet, with mains or a large battery | Wi-Fi |
| Many devices in a home, with a common ecosystem | Thread with Matter, or Zigbee |
| Kilometres and a few bytes | LoRaWAN or NB-IoT |

On paper: bytes a day, delay allowed, distance with walls, life of the battery. A certified module saves certifying the radio; changing its antenna may undo that.

## 2. Energy, before the board

Mean current = sum of (current × time) ÷ period. Hours = 70 % of the capacity ÷ mean current. In BLE the advertising and connection intervals decide. In Wi-Fi, each connection does: send seldom and in batches, and reconnect to the known channel. Measure it with a power analyser: a multimeter does not see the peaks.

## 3. How it gets the key of the network

| Way | For | Against |
|---|---|---|
| Bluetooth from the app | The phone stays in the app and gets the confirmation | Memory: about 110 KB on an ESP32 while it lasts |
| Its own access point | Any phone | The person has to change network, on an iPhone by hand; the confirmation may get lost |
| Loaded at the factory or by cable | Fleets | Somebody has to do it |

- The session is encrypted by the application, whatever the link does, and **whoever sets it up proves that they have it in hand**: a code of its own on each label. In ESP-IDF, security 2 (SRP6a).
- The window opens with a button, lasts minutes and closes by itself. No password common to all the units.
- It says which one it was: network not found, wrong key, or no internet. And it keeps the old network until the new one works.
- The key is stored encrypted. Whoever opens the box reads the flash. Resetting deletes it.

## 4. Bluetooth that behaves

- One characteristic for each thing. Notify rather than ask again and again. Negotiate the packet size, never assume it.
- Pairing with “just works” does not stop somebody in the middle. If what travels matters, a code or another channel.
- The device proposes the intervals and **the phone decides**: handle the refusal. Phones change address: do not recognise them by it. Foresee that the phone forgets the pairing and the device does not.

## 5. When the link falls

Growing waits with some chance in them: a thousand devices that come back at once after a power cut bring the server down. A limited queue without a network, a clock that knows that it is not set, and a light that says what is happening.

## 6. Tests

| Test | Passes if |
|---|---|
| Walk away noting the signal, in a real house, with the hand and the final box | At the farthest point needed, 10 dB or more are left over the sensitivity |
| Router restarted, key changed, network of 5 GHz only or WPA3 only | It reconnects, or it says what is wrong |
| 100 pairings with iPhone and three Androids, the app in the background | None needs a restart |
| The update over the air, cut halfway | It starts with the earlier version |
| Somebody from outside sets it up with the leaflet and no help | Under three minutes |
