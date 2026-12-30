# Renders materials\audio_plan.json to WAV files with the built-in offline Windows voice.
# Existing files are never overwritten.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech

$root = Split-Path -Parent $PSScriptRoot
$planPath = Join-Path $root 'materials\audio_plan.json'
$plan = Get-Content $planPath -Raw -Encoding utf8 | ConvertFrom-Json

$format = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(
    16000,
    [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,
    [System.Speech.AudioFormat.AudioChannel]::Mono
)

foreach ($clip in $plan.clips) {
    $path = Join-Path $root "materials\audio\$($clip.file)"
    if (Test-Path $path) {
        "exists: $($clip.file)"
        continue
    }

    $voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
    $voice.SelectVoice('Microsoft Zira Desktop')
    $voice.Rate = -2
    $voice.Volume = 100
    $voice.SetOutputToWaveFile($path, $format)
    $voice.Speak($clip.say)
    $voice.Dispose()

    '{0}: {1} bytes' -f $clip.file, (Get-Item $path).Length
}
