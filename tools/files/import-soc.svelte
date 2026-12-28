    <HRule title="Songs of the Church (SOC)" />
    <p style="opacity: 0.7;margin-bottom: 8px;">Load SOC PowerPoint or PDF files you already have. Start each file name with its hymn number (for example "45 Amazing Grace.pdf"), then type 45 in search to call it up.</p>
    <div style="display: flex;gap: 5px;margin-bottom: 10px;">
        <MaterialButton
            variant="outlined"
            style="justify-content: start;flex: 1;min-height: 50px;font-weight: normal;"
            on:click={() => {
                markSocImport()
                sendMain(Main.IMPORT, { channel: "pdf", format: { name: "PDF", extensions: ["pdf"] } })
                activePopup.set(null)
            }}
        >
            <img style="height: 50px;width: 60px;" src="./import-logos/pdf.webp" alt="PDF-logo" draggable={false} />
            <p>SOC PDF files</p>
        </MaterialButton>
        <MaterialButton variant="outlined" style="justify-content: start;flex: 1;min-height: 50px;font-weight: normal;" on:click={() => {
                markSocImport()
                pptText()
            }}>
            <img style="height: 50px;width: 60px;" src="./import-logos/powerpoint.webp" alt="PowerPoint-logo" draggable={false} />
            <p>SOC PowerPoint files</p>
        </MaterialButton>
        <MaterialButton variant="outlined" style="justify-content: start;flex: 1;min-height: 50px;font-weight: normal;" title={SOC_DOWNLOAD_PAGE} on:click={() => sendMain(Main.URL, SOC_DOWNLOAD_PAGE)}>
            <Icon id="launch" size={1.6} white />
            <p>Get SOC files online</p>
        </MaterialButton>
    </div>

    <HRule title="Hymn packs and setup" />
    <div style="display: flex;gap: 5px;margin-bottom: 10px;">
        <MaterialButton
            variant="outlined"
            style="justify-content: start;flex: 1;min-height: 50px;font-weight: normal;"
            on:click={() => {
                sendMain(Main.IMPORT, { channel: "freeshow_project", format: { name: "Hymn pack", extensions: ["project", "shows", "json", "zip"], id: "freeshow_project" } })
                activePopup.set(null)
            }}
        >
            <Icon id="import" size={1.6} white />
            <p>Open a hymn pack</p>
        </MaterialButton>
        <MaterialButton variant="outlined" style="justify-content: start;flex: 1;min-height: 50px;font-weight: normal;" on:click={() => activePopup.set("ijosin_welcome")}>
            <Icon id="info" size={1.6} white />
            <p>Open the welcome guide</p>
        </MaterialButton>
    </div>
    <p style="opacity: 0.7;margin-bottom: 10px;">To share your own songs, right-click a song category on the left and choose "Share as hymn pack".</p>

    <HRule title="Other files" />

