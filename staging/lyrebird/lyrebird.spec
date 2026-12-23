%global forgeurl https://gitlab.torproject.org/tpo/anti-censorship/pluggable-transports/lyrebird
%global tag 0.10.2
Version:        %{tag}
%global source_date_epoch_from_changelog 0
%global debug_package %{nil}
%global gomodulesmode GO111MODULE=on
%forgemeta

# ---------------------------------------------------------------------------
# Manual source downloads (browser only)
#
# gitlab.torproject.org serves a cookie/JavaScript challenge to scripted
# downloads, so these archives must be fetched in a web browser and uploaded
# to the GitHub release referenced by the mirror macro below, under the
# exact file names shown. Update these links whenever a tag/ref changes.
# e.g.
#
# Source0  (lyrebird, tag 0.10.2):
#   https://gitlab.torproject.org/tpo/anti-censorship/pluggable-transports/lyrebird/-/archive/0.10.2/lyrebird-0.10.2.tar.bz2?ref_type=tags
#
# Source10 (goptlib, tag v1.6.0):
#   https://gitlab.torproject.org/tpo/anti-censorship/pluggable-transports/goptlib/-/archive/v1.6.0/goptlib-v1.6.0.tar.bz2?ref_type=tags
#
# Source11 (snowflake, tag v2.15.5):
#   https://gitlab.torproject.org/tpo/anti-censorship/pluggable-transports/snowflake/-/archive/v2.15.5/snowflake-v2.15.5.tar.bz2?ref_type=tags
#
# Source12 (webtunnel, tag v0.0.7):
#   https://gitlab.torproject.org/tpo/anti-censorship/pluggable-transports/webtunnel/-/archive/v0.0.7/webtunnel-v0.0.7.tar.bz2?ref_type=tags
#
# Source13 (ptutil, commit 418f76dcf315):
#   https://gitlab.torproject.org/tpo/anti-censorship/pluggable-transports/ptutil/-/archive/418f76dcf315/ptutil-418f76dcf315.tar.bz2
#
# Browsers save the files without the "?ref_type=..." suffix. Verify each one
# with "file" (must say bzip2, not HTML) and "tar -tjf" (top-level directory
# must match the name used in %%prep).
# ---------------------------------------------------------------------------

# All other Go modules are fetched from proxy.golang.org at build time
# (enable internet access in the Copr project settings).
%global mirror   https://github.com/RebornRider/copr-packages/releases/download/source-artefacts
%global ptpath   gitlab.torproject.org/tpo/anti-censorship/pluggable-transports

%global goptlib_ref    v1.6.0
%global snowflake_ref  v2.15.5
%global webtunnel_ref  v0.0.7
%global ptutil_ref     418f76dcf315

Name:           lyrebird
Release:        %autorelease -b 1
Summary:        Tor pluggable transport
# LICENSE is BSD-2-Clause (Tor/Yawning Angel) AND BSD-3-Clause (Go Authors);
# LICENSE-GPL3.txt covers bundled GPLv3 code. Statically linked dependencies
# carry further licenses (MIT, Apache-2.0, ...) not enumerated here.
License:        BSD-2-Clause AND BSD-3-Clause AND GPL-3.0-or-later
URL:            %{forgeurl}
Source0:        %{mirror}/%{archivename}.%{archiveext}
Source10:       %{mirror}/goptlib-%{goptlib_ref}.%{archiveext}
Source11:       %{mirror}/snowflake-%{snowflake_ref}.%{archiveext}
Source12:       %{mirror}/webtunnel-%{webtunnel_ref}.%{archiveext}
Source13:       %{mirror}/ptutil-%{ptutil_ref}.%{archiveext}

# go.mod declares "go 1.26.10"; Fedora builds with GOTOOLCHAIN=local.
BuildRequires:  golang-bin >= 1.26.10
BuildRequires:  go-rpm-macros

%description
Lyrebird is the Tor Project's maintained fork of obfs4proxy, providing a
pluggable transport for Tor. It supports multiple obfuscation protocols:
obfs2/3/4, the Meek client, the ScrambleSuit client, Snowflake, and the
WebTunnel client.

%prep
%forgeautosetup
mkdir -p _deps
for s in %{SOURCE10} %{SOURCE11} %{SOURCE12} %{SOURCE13}; do
  tar -xf "$s" -C _deps
done
# Resolve Tor GitLab modules from the bundled sources instead of the network.
go mod edit \
  -replace=%{ptpath}/goptlib=./_deps/goptlib-%{goptlib_ref} \
  -replace=%{ptpath}/snowflake/v2=./_deps/snowflake-%{snowflake_ref} \
  -replace=%{ptpath}/webtunnel=./_deps/webtunnel-%{webtunnel_ref} \
  -replace=%{ptpath}/ptutil=./_deps/ptutil-%{ptutil_ref}

%build
# Fedora's go.env defaults to GOPROXY=direct / GOSUMDB=off; use the public
# proxy only, so nothing ever tries to contact gitlab.torproject.org.
export GOPROXY=https://proxy.golang.org
export LDFLAGS="$LDFLAGS -X main.lyrebirdVersion=%{version}"
%gobuild -o %{name} ./cmd/%{name}

%install
install -Dpm 0755 -t %{buildroot}%{_bindir} %{name}
install -Dpm 0644 -t %{buildroot}%{_mandir}/man1 doc/%{name}.1

%files
%license LICENSE LICENSE-GPL3.txt
%doc README.md ChangeLog doc/obfs4-spec.txt
%{_bindir}/%{name}
%{_mandir}/man1/%{name}.1*

%changelog
%autochangelog
