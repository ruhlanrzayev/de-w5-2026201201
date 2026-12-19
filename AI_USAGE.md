# AI istifadesi

## Alet
Claude (Anthropic), chat interfeysi.

## Harada istifade etdim
- Layihenin strukturu ve ilk kod versiyasi (ingest, API, client, testler) AI terefinden yazildi.
- Hava API-sinin secimi (Open-Meteo) uzre meslehet aldim.

## Ozum ne etdim
- Kodu oz komputerimde isletdim: ingest ile real Open-Meteo datasini cekdim, API-ni ve client-i yoxladim, testleri isletdim.
- Endpointleri curl ve brauzer ile yoxladim.
- API-ni oz komputerimde isletdim (`python src/api.py`) ve endpointleri brauzerde yoxladim.
- Testleri isletdim (`python -m pytest`) ve neticelerine baxdim.
- Kodun hissələrini oxuyub basa dusmeye calisdim; basa dusmediyim yerleri AI-dan soruşdum.
- `curl` ile API-ni yoxladim: yanlis parametrde 400, namelum seherde 404 gorduyum.
- `src/client.py` scripti ile oz API-mden data oxudum.

