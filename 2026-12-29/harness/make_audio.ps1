# Renders materials\audio_plan.json to WAV files with the built-in offline Windows voice (Zira, English). No network needed.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$plan = Get-Content (Join-Path $root 'materials\audio_plan.json') -Raw -Encoding utf8 | ConvertFrom-Json
Add-Type -AssemblyName System.Speech
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
foreach ($c in $plan.clips) {
  $path = Join-Path $root ("materials\audio\" + $c.file)
  if (Test-Path $path) { "exists: $($c.file)"; continue }
  $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
  $s.SelectVoice('Microsoft Zira Desktop'); $s.Rate = -2; $s.Volume = 100
  $s.SetOutputToWaveFile($path, $fmt); $s.Speak($c.say); $s.Dispose()
  "{0}: {1} bytes" -f $c.file, (Get-Item $path).Length
}
