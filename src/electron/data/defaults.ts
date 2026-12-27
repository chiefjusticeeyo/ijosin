import type { SaveListSettings, SaveListSyncedSettings } from "../../types/Save"

export const defaultConfig = { loaded: false, maximized: true, bounds: { width: 800, height: 600, x: 0, y: 0 }, dataPath: null, disableHardwareAcceleration: null, graphicsDevice: null }

export const defaultGroups = {
    break: { name: "break", default: true, color: "#f5255e" },
    bridge: { name: "bridge", default: true, color: "#f52598", shortcut: "B" },
    chorus: { name: "chorus", default: true, color: "#f525d2", shortcut: "C" },
    intro: { name: "intro", default: true, color: "#d525f5" },
    outro: { name: "outro", default: true, color: "#a525f5" },
    pre_chorus: { name: "pre_chorus", default: true, color: "#8825f5" },
    tag: { name: "tag", default: true, color: "#7525f5" },
    verse: { name: "verse", default: true, color: "#5825f5", shortcut: "V" }
}

export const defaultSettings: { [key in SaveListSettings]: any } = {
    initialized: false,
    outLocked: false,
    outputs: {
        default: {
            enabled: true,
            active: true,
            name: "Primary",
            color: "#a8324a",
            bounds: { x: 0, y: 0, width: 1920, height: 1080 },
            screen: null,
            style: "default",
            show: {}
        }
    },
    sorted: {},
    openedFolders: ["default"],
    activeProject: null,
    alertUpdates: true,
    autoOutput: false,
    autosave: "15min",
    timeFormat: "24",
    ports: { remote: 5510, stage: 5511 },
    disabledServers: {},
    serverData: {},
    maxConnections: 10,
    mediaFolders: {},
    audioFolders: {},
    resized: {
        leftPanel: 290,
        rightPanel: 290,
        leftPanelDrawer: 290,
        rightPanelDrawer: 290
    },
    slidesOptions: { columns: 4, mode: "grid" },
    mediaOptions: { columns: 5, mode: "grid" },
    drawerTabsData: {},
    drawer: { height: 300, stored: null },
    language: null,
    customFonts: [],
    labelsDisabled: false,
    groupNumbers: true,
    fullColors: false,
    formatNewShow: false,
    lockedOverlays: {},
    activeScenes: {},
    splitLines: 0,
    theme: "default",
    transitionData: {
        text: { type: "fade", duration: 500, easing: "sine" },
        media: { type: "fade", duration: 800, easing: "sine" }
    },
    audioRouting: {},
    audioChannelsData: {},
    cloudSyncData: {},
    driveData: { mainFolderId: null, disabled: false, initializeMethod: null, disableUpload: false },
    calendarAddShow: "",
    metronome: {},
    audioEffects: {},
    audioEffectPresets: {},
    effectsLibrary: [],
    special: {},
    timeline: {},
    timecode: {},
    contentProviderData: {
        planningcenter: {
            localAlways: false
        },
        churchApps: {
            syncCategories: ["song"]
        }
    },
    obsData: {},
    ai: {}
}

export const defaultSyncedSettings: { [key in SaveListSyncedSettings]: any } = {
    categories: {
        song: { name: "category.song", icon: "song", default: true },
        presentation: { name: "category.presentation", icon: "presentation", default: true }
    },
    drawSettings: {},
    overlayCategories: {
        offers: { name: "category.offers", icon: "cash", default: true },
        notice: { name: "category.notice", icon: "info", default: true },
        visuals: { name: "category.visuals", icon: "star", default: true }
    },
    templateCategories: {
        song: { name: "category.song", icon: "song", default: true },
        presentation: { name: "category.presentation", icon: "presentation", default: true },
        scripture: { name: "category.scripture", icon: "scripture", default: true }
    },
    styles: {},
    profiles: {},
    timers: {
        default: { name: "05:00", type: "counter", start: 300, end: 0 }
    },
    variables: {
        default: { name: "Counter", type: "number" }
    },
    scenes: {},
    interactions: {},
    audioStreams: {},
    audioPlaylists: {},
    scriptures: {
        "5df36c5139945325": { name: "King James Version", id: "5df36c5139945325" },
        "64e7f1b212e95442": { name: "American Standard Version", id: "64e7f1b212e95442" },
        "9492c7ed90665855": { name: "World English Bible", id: "9492c7ed90665855" },
        "cc619961ef475e76": { name: "Berean Standard Bible", id: "cc619961ef475e76" },
        "9d3876380e855a85": { name: "Revised Version 1885", id: "9d3876380e855a85" },
        "1192f3419c3c56a5": { name: "Darby Translation", id: "1192f3419c3c56a5" },
        "8f838a500c5a5638": { name: "Bibeli Mimo Yoruba Ode-Oni (Biblica Open Yoruba Contemporary Bible)", id: "8f838a500c5a5638" },
        "b6564937f2785634": { name: "Baibulu Nso Igbo (Biblica Open Igbo Contemporary Bible)", id: "b6564937f2785634" },
        "a0b950b9340b56b1": { name: "Littafi Mai Tsarki Hausa (Biblica Open Hausa Contemporary Bible)", id: "a0b950b9340b56b1" }
    },
    scriptureSettings: {
        template: "scripture",
        versesPerSlide: 3,
        verseNumbers: true,
        showVersion: false,
        showVerse: true,
        referenceDivider: ":"
    },
    groups: defaultGroups,
    midiIn: {},
    emitters: {},
    playerVideos: {},
    videoMarkers: {},
    calendars: {},
    mediaTags: {},
    playerTags: {},
    actionTags: {},
    variableTags: {},
    timerTags: {},
    customizedIcons: { disabled: [], svg: [] },
    globalTags: {},
    globalRegexes: {},
    customMetadata: { disabled: [], custom: [] },
    effects: {},
    deletedDefaults: {},
    syncedOutputs: {},
    providerItemLinks: {}
}
