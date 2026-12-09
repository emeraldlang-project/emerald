async function downloadHandler(url) {
    try {
        // Scarica il file raw in URL.
        // Questa funzione non è usata nella pagina dei download, ma è usata nella pagina dei materiali per scaricare il logo e le risorse.

        // Scarica il file
        const response = await fetch(url);

        // Controlla se la richiesta è andata a buon fine
        if (!response.ok) {
            throw new Error(`Errore HTTP: ${response.status}`);
        }

        // Ottiene il file come Blob
        const blob = await response.blob();

        // Crea un URL temporaneo
        const blobUrl = URL.createObjectURL(blob);

        // Crea un link per il download
        const link = document.createElement('a');
        link.href = blobUrl;

        // Nome del file ricavato dall'URL
        link.download = decodeURIComponent(
            url.split('/').pop().split('?')[0]
        ) || 'download';

        // Avvia il download
        document.body.appendChild(link);
        link.click();

        // Pulisce le risorse
        link.remove();
        URL.revokeObjectURL(blobUrl);

    } catch (error) {
        console.error('Errore durante il download del file:', error);
    }
}