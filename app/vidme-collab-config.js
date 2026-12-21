/* =====================================================================
 * Vid.me × FortFlix.io — SUPPORTER COLLAB CONFIG
 * ---------------------------------------------------------------------
 * Edit ONLY this file to update the collab card in the FortFlix web app.
 *
 * status: "announced" = codes shown with a "goes live with the collab
 *         update" note (the codes are NOT in the FortFlix.io game yet)
 *         "live"      = codes are redeemable in FortFlix.io right now
 * When the in-game collab update ships, change ONLY the status line below
 * from "announced" to "live".
 * ===================================================================== */
window.VIDME_COLLAB = {
  status: "announced",

  brand: {
    partner: "Vid.me",
    partnerShort: "Vid.me",
    game: "FortFlix.io",
    studio: "MAXCOM ENTERPRISES"
  },

  /* Vid.me confirmed brand palette (mild, eye-safe) */
  colors: {
    primary:    "#5865f2",   /* Vid.me blurple (primary accent) */
    secondary:  "#4752c4",   /* soft blurple accent */
    bannerFrom: "#1e2128",   /* dark slate base */
    bannerTo:   "#272b34",   /* dark slate base */
    slate:      "#2d323d",   /* dark slate cards */
    sky:        "#3b9eff",   /* soft sky blue highlight */
    gold:       "#e6c67c",   /* warm Supporter gold (Supporter/gift trim) */
    live:       "#d84a4e"    /* live coral-red */
  },

  title: "Vid.me × FortFlix Supporter Collab",
  tagline: "Exclusive Vid.me Supporter Outfit and Vid.me Wing Glider. Either collab code unlocks both.",

  /* Both rewards are unlocked by EITHER code below */
  rewards: [
    {
      kind: "Outfit / Skin",
      reward: "Vid.me Supporter Outfit",
      icon: "🎧",
      blurb: "Exclusive collab outfit with the headset + live broadcast wave motif and Supporter gold trim."
    },
    {
      kind: "Glider",
      reward: "Vid.me Wing Glider",
      icon: "🪽",
      blurb: "Exclusive collab glider with a sleek MAXCOM-style wing sweep and Supporter gold trim."
    }
  ],

  codes: [
    {
      code: "VIDMESUPPORTER",
      label: "Main code",
      unlocks: "Unlocks BOTH the Vid.me Supporter Outfit and the Vid.me Wing Glider"
    },
    {
      code: "VIDMECOLLAB",
      label: "Companion code",
      unlocks: "Also unlocks BOTH the Vid.me Supporter Outfit and the Vid.me Wing Glider"
    }
  ],

  statusText: {
    announced: "Collab codes announced. They unlock in FortFlix.io when the Vid.me collab update arrives, so copy them now and keep them ready.",
    live: "Live now! Redeem these codes in FortFlix.io."
  },

  howTo: [
    "Open FortFlix.io on your phone, PC or web.",
    "Go to Settings › Codes, tap the ticket in the top bar, or use the code box in the Store.",
    "Paste VIDMESUPPORTER (or the companion code VIDMECOLLAB) and tap Redeem.",
    "Find your Vid.me Supporter Outfit and Vid.me Wing Glider in the Locker and equip them."
  ],

  partnerUrl: ""   /* optional link to Vid.me, fill in when Vid.me shares it */
};
