{
  description = "Experimental flake for docker container";

  inputs = {
    nixpkgs.url = "nixpkgs/nixos-23.11";
    #nixpkgs-unstable.url = "nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
  let
    system = "x86_64-linux";
    pkgs = nixpkgs.legacyPackages.${system};
    python3Packages = pkgs.python3.pkgs;

    pkg-pihole = (py : py.buildPythonPackage rec {
      pname = "PiHole-api";
      version = "2.6";
      format = "setuptools";
      #pyproject = true;
      doCheck = false;

      src = py.fetchPypi {
        inherit pname version;
        hash = "sha256-BVCFYD8TDrdWhgsyoMcFyCqJlgyeQrlldC4EY3KWZRU=";
      };
      build-system = [
        py.setuptools
        py.setuptools-scm
      ];
      propagatedBuildInputs = [
        py.requests
        py.python-dateutil
      ];
      meta = {
        #changelog = "https://github.com/pytest-dev/pytest/releases/tag/${version}";
        description = "A python3 wrapper for the pihole api";
        homepage = "https://pythonhosted.org/PiHole-api";
        #license = lib.licenses.mit;
      };
    }) pkgs.python3Packages;

    deps = [
      pkgs.sqlite
      # ieee-data
      # tcpdump
      (pkgs.python3.withPackages (ps:
        [ ps.django pkg-pihole ps.paramiko ps.setuptools ]))
    ];
    contUtils = [
      pkgs.busybox
      #pkgs.bash
      pkgs.dockerTools.binSh
    ];
    devUtils = [
      pkgs.tcsh
      pkgs.git
    ];

    # sdist = pkgs.runCommand "make-sdist"
    #   { buildInputs = [pkgs.python3]; }
    #   ''
    #      mkdir src
    #      cp -r ${./.}/* src
    #      cd src
    #      python setup.py sdist -d $out
    #   '';

    myApp = pkgs.python3.pkgs.buildPythonPackage {
      pname = "router_snoop";
      version = "1.2.1";
      #pyproject = true;

      src = ./.;
      build-system = with python3Packages; [
        setuptools
        wheel
      ];
      dependencies = deps;

      # has no tests
      doCheck = false;

      meta = {
        description = "Django server for router logsnooping container";
        #license = lib.licenses.bsd3;
        license = ./LICENSE;
      };
    };

  in {
    # packages.${system}.default = pkgs.ociTools.buildContainer {
    #   args = [
    #     (pkgs.lib.getExe pkgs.bash)
    #   ];
    #   #mounts = {};
    #   readonly = false;
    # };

    #packages.${system}.default = myApp;

    packages.${system}.default = pkgs.dockerTools.buildLayeredImage {
      name = myApp.pname;
      tag = "latest";
      created = "2024-09-15";
      contents = deps ++ contUtils ++ [ myApp ];
      enableFakechroot = true;
      #extraCommands = ''
      fakeRootCommands = ''
        echo myApp= ${myApp}
        echo pwd= $(pwd)
        mkdir -p /app/
        ln -s ${myApp}/lib/python3.11/site-packages /app/
        for i in site-packages/manage.py site-packages/hosts \
                 site-packages/dns site-packages/dnspihole \
                 site-packages/logsnoop \
                 /opt/db db/db.sqlite3 ; do
          ln -s $i /app/
        done
        ln -s /lib/python3.11/site-packages/pihole /app/
      '';
      config = {
        EntryPoint = [ "python3" "manage.py" ];
        Cmd = [ "runserver" "0.0.0.0:8000" ];
        #Cmd = [ "${pkgs.lib.getExe pkgs.bash}" ];
        WorkingDir = "/app";
        Volumes = { "/opt/db" = { }; };
        ExposedPorts = { "8000/tcp" = { }; };
      };
    };

    devShells.${system}.default =
      pkgs.mkShellNoCC {
        name = "rrd_view";
        # nativeBuildInputs =
        packages = deps ++ devUtils ++ [ myApp ];
        shellHook = ''
          echo "Nix Dev environment (should exec tcsh)"
          echo "self= ${self}"
          # exec tcsh
        '';
      };

  };
}

