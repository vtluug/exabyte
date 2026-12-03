{
  description = "One in an Exabyte - Tech Surf";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      pkgs = nixpkgs.legacyPackages.x86_64-linux;

      exabyte = pkgs.rustPlatform.buildRustPackage {
        pname = "exabyte";
        version = "1.0.0";
        src = self;
        cargoLock.lockFile = ./Cargo.lock;
        nativeBuildInputs = [ pkgs.makeWrapper ];
        postInstall = ''
          mkdir -p $out/share/exabyte/data
          cp -r index.html party.html favicon.svg css js vendor $out/share/exabyte/
          cp data/meta.json $out/share/exabyte/data/
          cp -r data/questions $out/share/exabyte/data/
          wrapProgram $out/bin/exabyte --set-default EXABYTE_ROOT $out/share/exabyte
        '';
      };
    in
    {
      packages.x86_64-linux = {
        default = exabyte;
        inherit exabyte;

        image = pkgs.dockerTools.buildLayeredImage {
          name = "exabyte";
          tag = "latest";
          config = {
            Cmd = [ "${exabyte}/bin/exabyte" ];
            Env = [ "PORT=8080" ];
            ExposedPorts = { "8080/tcp" = { }; };
          };
        };
      };

      apps.x86_64-linux.default = {
        type = "app";
        program = "${exabyte}/bin/exabyte";
      };

      devShells.x86_64-linux.default = pkgs.mkShell {
        packages = with pkgs; [ cargo rustc rustfmt clippy rust-analyzer python3 ];
      };
    };
}
