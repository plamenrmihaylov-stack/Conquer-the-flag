#Requires -Version 5.1
[CmdletBinding(SupportsShouldProcess)]
param(
    [ValidateSet('Inspect','InstallHost','EnablePmu','DisablePmu')]
    [string]$Action = 'Inspect',
    [guid]$VMId = [guid]::Empty
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$cpu = @(Get-CimInstance Win32_Processor)
if ($cpu.Count -eq 0 -or @($cpu | Where-Object { $_.Manufacturer -ne 'GenuineIntel' }).Count) {
    throw 'An Intel host is required.'
}
$feature = Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All
if ($Action -eq 'InstallHost') {
    if ($feature.State -eq 'Enabled') { Write-Output 'Hyper-V already enabled.'; return }
    if ($feature.State -ne 'Disabled') { throw 'Inspect pending Windows feature changes first.' }
    if ($PSCmdlet.ShouldProcess('Windows Hyper-V role and tools','Enable without restarting')) {
        Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All -All -NoRestart
    }
    return
}
if ($VMId -eq [guid]::Empty) {
    if ($Action -ne 'Inspect') { throw 'Specify the GUID of the dedicated Linux VM.' }
    [pscustomobject]@{
        Processor = $cpu[0].Name
        HyperV = [string]$feature.State
        Tools = [bool](Get-Command Set-VMProcessor -ErrorAction SilentlyContinue)
    }
    return
}
if ($feature.State -ne 'Enabled') { throw 'Full Hyper-V is unavailable. No VM changed.' }
Import-Module Hyper-V
$vm = Get-VM -Id $VMId
$processor = Get-VMProcessor -VM $vm
if ($Action -eq 'Inspect') {
    $processor | Select-Object VMId,ExposeVirtualizationExtensions,*Perfmon*
    return
}
if ($vm.State -ne 'Off') { throw 'VM must already be off.' }
if ([version]$vm.Version -lt [version]'9.1') { throw 'VM configuration 9.1 or later required.' }
if ($processor.ExposeVirtualizationExtensions) { throw 'Use a dedicated non-nested VM.' }
if (-not (Get-Command Set-VMProcessor).Parameters.ContainsKey('Perfmon')) {
    throw 'The installed Hyper-V module lacks Perfmon support.'
}
if (-not $processor.PSObject.Properties['Perfmon']) {
    throw 'Cannot verify existing Perfmon settings. No change made.'
}
$current = @($processor.Perfmon | Where-Object { $_ -and $_ -ne 'None' })
if (@($current | Where-Object { $_ -ne 'pmu' }).Count) {
    throw 'Existing performance components detected. Refusing to replace them.'
}
$desired = @()
if ($Action -eq 'EnablePmu') { $desired = @('pmu') }
if ($current.Count -eq $desired.Count) { Write-Output 'Requested state already configured.'; return }
if ($PSCmdlet.ShouldProcess("VM $VMId", $Action)) {
    if ([System.Management.Automation.WildcardPattern]::ContainsWildcardCharacters($vm.Name)) {
        throw 'A literal, unique VM name is required.'
    }
    $matchesByName = @(Get-VM -Name $vm.Name)
    if ($matchesByName.Count -ne 1 -or $matchesByName[0].Id -ne $VMId) {
        throw 'VM name is ambiguous.'
    }
    Set-VMProcessor -VMName $vm.Name -Perfmon $desired
    $after = Get-VMProcessor -VM $vm
    $actual = @($after.Perfmon | Where-Object { $_ -and $_ -ne 'None' })
    if (($actual -join ',') -ne ($desired -join ',')) { throw 'Perfmon readback mismatch.' }
    Write-Output 'Hyper-V configuration verified. Check hardware counters inside the guest.'
}
