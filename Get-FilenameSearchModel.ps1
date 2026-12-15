$ErrorActionPreference = 'Stop'
$destination = Join-Path $PSScriptRoot '.models\filename-e5'
New-Item -ItemType Directory -Force -Path $destination | Out-Null

$files = @(
    @{
        Name = 'model.onnx'
        Url = 'https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/onnx/model_int8.onnx'
        SHA256 = '4d24e2bc01a447951524466ef533e52944bf48509e6552810bcee1a2711cb02c'
    },
    @{
        Name = 'tokenizer.json'
        Url = 'https://huggingface.co/intfloat/multilingual-e5-small/resolve/614241f622f53c4eeff9890bdc4f31cfecc418b3/tokenizer.json'
        SHA256 = '0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39'
    }
)

foreach ($file in $files) {
    $target = Join-Path $destination $file.Name
    if ((Test-Path -LiteralPath $target) -and (Get-FileHash -LiteralPath $target).Hash -eq $file.SHA256) {
        continue
    }
    $temporary = "$target.part"
    curl.exe --fail --location --retry 2 --max-time 300 $file.Url --output $temporary
    if ($LASTEXITCODE -ne 0 -or (Get-FileHash -LiteralPath $temporary).Hash -ne $file.SHA256) {
        throw "Could not verify $($file.Name)."
    }
    Move-Item -LiteralPath $temporary -Destination $target -Force
}
Get-Item -LiteralPath $destination | Select-Object -ExpandProperty FullName
