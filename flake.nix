{
  description = "todo-list-cli tooling: JDK, sbt, formatter, just, nono, Claude Code, Node for architecture/Backstage";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

  outputs = {nixpkgs, ...}: let
    systems = ["x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin"];
    forEachSystem = f:
      nixpkgs.lib.genAttrs systems (system:
        f (import nixpkgs {
          inherit system;
          config.allowUnfreePredicate = pkg: nixpkgs.lib.getName pkg == "claude-code";
        }));
  in {
    devShells = forEachSystem (pkgs: rec {
      # Participant shell on handout machines.
      default = pkgs.mkShellNoCC {
        packages = [
          pkgs.git
          pkgs.jdk21
          pkgs.sbt
          pkgs.scalafmt
          pkgs.just
          pkgs.nono
          pkgs.jq
          pkgs.yq-go
          pkgs.claude-code
          # v20 architecture track: Backstage POC (Node 22|24, Yarn via corepack / vendored yarnPath)
          pkgs.nodejs_22
          # TechDocs local generator (app-config.architecture.yaml runIn: local)
          (pkgs.python3.withPackages (ps: [
            ps.mkdocs
            ps.mkdocs-material
          ]))
        ];
        # Keep sbt and coursier caches out of $HOME. $PWD is where
        # `nix develop` was started, normally the repo root.
        shellHook = ''
          # Prefer Nix bash 5 so just shebang recipes get mapfile (macOS /bin/bash is 3.2).
          export PATH="${pkgs.bash}/bin:$PATH"
          export HIVEMIND_SHELL=default
          export COURSIER_CACHE=$PWD/.cache/coursier
          export SBT_OPTS="-Dsbt.global.base=$PWD/.cache/sbt"
          # Prefer the POC's pinned Yarn 4.4.1 under backstage-app/.yarn/releases when present.
          if command -v corepack >/dev/null 2>&1; then
            corepack enable >/dev/null 2>&1 || true
          fi
          # just: nixpkgs already ships completions; expose them to whatever
          # interactive shell `nix develop` ends up in (shellHook often runs under
          # bash before zsh starts, so export FPATH/XDG rather than only detecting $SHELL).
          export XDG_DATA_DIRS="${pkgs.just}/share''${XDG_DATA_DIRS:+:$XDG_DATA_DIRS}"
          export FPATH="${pkgs.just}/share/zsh/site-functions''${FPATH:+:$FPATH}"
          if [[ -n "''${ZSH_VERSION:-}" ]]; then
            fpath=(${pkgs.just}/share/zsh/site-functions $fpath)
            autoload -Uz _just
            compdef _just just 2>/dev/null || true
          elif [[ -n "''${BASH_VERSION:-}" ]]; then
            # shellcheck disable=SC1091
            source ${pkgs.just}/share/bash-completion/completions/just.bash 2>/dev/null || true
          fi
          "$PWD/scripts/banner" "develop shell"
        '';
      };
      # Director shell for harness and presentation/ work. inputsFrom merges
      # default's packages and shellHook, so changes to default reach it too.
      # nodejs_22 matches presentation/.nvmrc.
      outer = pkgs.mkShellNoCC {
        inputsFrom = [default];
        packages = [
          pkgs.python3
          pkgs.scala-cli
          pkgs.nodejs_22
        ];
        # Runs after default's shellHook (inputsFrom); overrides the shell marker.
        shellHook = ''
          export HIVEMIND_SHELL=outer
        '';
      };
    });
  };
}
