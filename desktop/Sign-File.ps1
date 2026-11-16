param(
    [Parameter(Mandatory = $true)][string]$FilePath,
    [Parameter(Mandatory = $true)][string]$Thumbprint,
    [string]$TimestampServer
)
$ErrorActionPreference = 'Stop'
Import-Module Microsoft.PowerShell.Security
$certificate = Get-Item -LiteralPath ('Cert:\CurrentUser\My\' + $Thumbprint)
if (-not $certificate.HasPrivateKey) { throw 'The signing certificate has no available private key.' }
if ($certificate.NotAfter -le (Get-Date)) { throw 'The signing certificate has expired.' }
$parameters = @{ FilePath = $FilePath; Certificate = $certificate; HashAlgorithm = 'SHA256' }
if ($TimestampServer) { $parameters.TimestampServer = $TimestampServer }
$result = Set-AuthenticodeSignature @parameters
if (-not $result.SignerCertificate -or $result.SignerCertificate.Thumbprint -ne $Thumbprint) {
    throw ('The file could not be signed: ' + $result.StatusMessage)
}
$localUntrustedRoot = ($certificate.Subject -eq $certificate.Issuer) -and ($result.StatusMessage -match 'ra.z|root')
if (($result.Status -eq 'UnknownError') -and -not $localUntrustedRoot) {
    throw ('Unexpected signature validation failure: ' + $result.StatusMessage)
}
if ($result.Status -notin @('Valid', 'NotTrusted', 'UnknownError')) {
    throw ('The signature could not be applied: ' + $result.StatusMessage)
}
Write-Output ('Signed ' + [System.IO.Path]::GetFileName($FilePath) + ' (' + $result.Status + ')')
