param([string]$Destination = (Join-Path $PSScriptRoot '.models\e5'))
$ErrorActionPreference = 'Stop'
$revision = '614241f622f53c4eeff9890bdc4f31cfecc418b3'
$files = @('config.json', 'model.safetensors', 'tokenizer.json', 'tokenizer_config.json',
           'special_tokens_map.json', 'modules.json', '1_Pooling/config.json', 'sentence_bert_config.json')
foreach ($file in $files) {
    $path = Join-Path $Destination $file
    New-Item -ItemType Directory -Path (Split-Path -Parent $path) -Force | Out-Null
    $temporary = "$path.part"
    curl.exe -fL --retry 2 --max-time 300 "https://huggingface.co/intfloat/multilingual-e5-small/resolve/$revision/$file" -o $temporary
    if ($LASTEXITCODE -ne 0) { throw "Could not download $file." }
    Move-Item -LiteralPath $temporary -Destination $path -Force
}
Write-Output ((Resolve-Path -LiteralPath $Destination).Path)

