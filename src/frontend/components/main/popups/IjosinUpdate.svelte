<script lang="ts">
    // ----- Ijosin -----
    // Update notice: a newer installer is on justiceelliseyo.com
    import { Main } from "../../../../types/IPC/Main"
    import { sendMain } from "../../../IPC/main"
    import { activePopup } from "../../../stores"
    import { ijosinUpdate, skipIjosinUpdate } from "../../../ijosin/features"
    import Icon from "../../helpers/Icon.svelte"
    import MaterialButton from "../../inputs/MaterialButton.svelte"

    function download() {
        if ($ijosinUpdate) sendMain(Main.URL, $ijosinUpdate.url)
        activePopup.set(null)
    }
    function later() {
        if ($ijosinUpdate) skipIjosinUpdate($ijosinUpdate.build)
        activePopup.set(null)
    }
</script>

<div class="main">
    <p>A new version of Ijosin Deck{$ijosinUpdate?.version ? " (" + $ijosinUpdate.version + ")" : ""} is ready to download. Your songs, Bibles and settings stay as they are when you install it.</p>
    {#if $ijosinUpdate?.notes}<p class="notes">{$ijosinUpdate.notes}</p>{/if}
    <div class="row">
        <MaterialButton variant="contained" style="flex: 1;" on:click={download}>
            <Icon id="download" size={1.2} />
            <p>Download</p>
        </MaterialButton>
        <MaterialButton variant="outlined" style="flex: 1;" on:click={later}>
            <p>Not now</p>
        </MaterialButton>
    </div>
</div>

<style>
    .main {
        display: flex;
        flex-direction: column;
        gap: 14px;
        max-width: 560px;
    }
    .main p {
        white-space: normal;
        line-height: 1.5;
    }
    .notes {
        opacity: 0.8;
    }
    .row {
        display: flex;
        gap: 10px;
    }
</style>
