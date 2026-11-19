# Serves this folder to your own browser at http://localhost:8765 and opens it. Nothing leaves this computer.
# Windows PowerShell has everything it needs, so nothing has to be installed. Close this window to stop it.
param([int]$Port = 8765, [switch]$NoOpen)

$root = [IO.Path]::GetFullPath((Split-Path -Parent $MyInvocation.MyCommand.Path))
$types = @{
  '.html' = 'text/html; charset=utf-8'; '.js' = 'text/javascript'; '.mjs' = 'text/javascript'; '.css' = 'text/css'
  '.json' = 'application/json'; '.png' = 'image/png'; '.jpg' = 'image/jpeg'; '.svg' = 'image/svg+xml'
  '.ico' = 'image/x-icon'; '.woff2' = 'font/woff2'; '.woff' = 'font/woff'; '.sgmap' = 'application/octet-stream'
}

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://localhost:$Port/")
try { $listener.Start() }
catch {
  Write-Host "Bombadil could not start on port $Port. Is it already running? ($($_.Exception.Message))"
  Read-Host 'Press Enter to close'
  exit 1
}

Write-Host "Bombadil demo is running at http://localhost:$Port/"
Write-Host 'Leave this window open while you play. Close it to stop.'
if (-not $NoOpen) { Start-Process "http://localhost:$Port/" }

while ($listener.IsListening) {
  $ctx = $listener.GetContext()
  try {
    $rel = [Uri]::UnescapeDataString($ctx.Request.Url.AbsolutePath).TrimStart('/')
    if ($rel -eq '') { $rel = 'index.html' }
    $file = [IO.Path]::GetFullPath((Join-Path $root $rel))
    # only files inside this folder, and never this script
    if (-not $file.StartsWith($root) -or -not (Test-Path -LiteralPath $file -PathType Leaf) -or $file -like '*.ps1') {
      $ctx.Response.StatusCode = 404
    } else {
      $ext = [IO.Path]::GetExtension($file).ToLower()
      $ctx.Response.ContentType = $(if ($types.ContainsKey($ext)) { $types[$ext] } else { 'application/octet-stream' })
      $ctx.Response.ContentLength64 = (Get-Item -LiteralPath $file).Length
      $stream = [IO.File]::OpenRead($file)
      try { $stream.CopyTo($ctx.Response.OutputStream) } finally { $stream.Dispose() }
    }
  } catch {
    # the browser stopped asking for a file part way: nothing to do
  } finally {
    try { $ctx.Response.Close() } catch { }
  }
}
