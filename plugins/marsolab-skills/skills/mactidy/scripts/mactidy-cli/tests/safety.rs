#![cfg(target_os = "macos")]

use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::PathBuf;
use std::process::{Command, Output};
use std::time::{SystemTime, UNIX_EPOCH};

struct Fixture(PathBuf);

impl Fixture {
    fn new() -> Self {
        let stamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let root = std::env::temp_dir().canonicalize().unwrap().join(format!(
            "mactidy-{}-{stamp}-{:?}",
            std::process::id(),
            std::thread::current().id()
        ));
        fs::create_dir(&root).unwrap();
        fs::create_dir(root.join("bin")).unwrap();
        fs::create_dir(root.join("project")).unwrap();
        Self(root)
    }

    fn stub(&self, name: &str, body: &str) {
        let path = self.0.join("bin").join(name);
        fs::write(&path, format!("#!/bin/sh\n{body}\n")).unwrap();
        fs::set_permissions(path, fs::Permissions::from_mode(0o700)).unwrap();
    }

    fn command(&self, program: &str) -> Command {
        let mut cmd = Command::new(program);
        cmd.env_clear()
            .env("HOME", &self.0)
            .env(
                "PATH",
                format!("{}/bin:/usr/bin:/bin:/usr/sbin:/sbin", self.0.display()),
            )
            .current_dir(&self.0);
        cmd
    }

    fn cli(&self) -> Command {
        self.command(env!("CARGO_BIN_EXE_mactidy"))
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        fs::remove_dir_all(&self.0).unwrap();
    }
}

fn success(output: Output) -> String {
    assert!(output.status.success(), "{output:?}");
    String::from_utf8(output.stdout).unwrap()
}

#[test]
fn bundled_version_matches_manifest() {
    let output = Fixture::new().cli().arg("--version").output().unwrap();
    assert_eq!(
        success(output).trim(),
        concat!("mactidy ", env!("CARGO_PKG_VERSION"))
    );
}

#[test]
fn retire_protects_ignored_data_even_after_confirmation() {
    let f = Fixture::new();
    let git = |args: &[&str]| {
        success(
            f.command("git")
                .args([
                    "-C",
                    "project",
                    "-c",
                    "user.name=Test",
                    "-c",
                    "user.email=test@example.invalid",
                ])
                .args(args)
                .output()
                .unwrap(),
        )
    };
    git(&["init", "-q", "-b", "main"]);
    fs::write(f.0.join("project/.gitignore"), ".env\ncache/\n").unwrap();
    git(&["add", ".gitignore"]);
    git(&["commit", "-qm", "fixture"]);
    git(&["worktree", "add", "-qb", "topic", "../linked"]);
    let linked = f.0.join("linked");
    let retire = || {
        f.cli()
            .args([
                "retire-worktree",
                "--repo",
                "project",
                "--path",
                "linked",
                "--merged-into",
                "main",
                "--confirm",
            ])
            .arg(&linked)
            .output()
            .unwrap()
    };
    for file in [".env", "cache/nested"] {
        let path = linked.join(file);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(&path, "keep").unwrap();
        let output = retire();
        assert!(!output.status.success(), "{output:?}");
        assert_eq!(fs::read_to_string(&path).unwrap(), "keep");
        fs::remove_file(path).unwrap();
    }
    fs::remove_dir(linked.join("cache")).unwrap();
    f.stub(
        "git",
        r#"if [ "$PWD" = "$HOME/linked" ] && [ "$1" = status ]; then
        if [ -e "$HOME/checked" ]; then echo keep > "$HOME/linked/.env"; fi
        touch "$HOME/checked"
    fi
    exec /usr/bin/git "$@""#,
    );
    assert!(!retire().status.success());
    assert!(linked.join(".env").exists());
    fs::remove_file(f.0.join("bin/git")).unwrap();
    fs::remove_file(linked.join(".env")).unwrap();
    success(retire());
    assert!(!linked.exists());
}

#[test]
fn trash_requires_positive_lsof_evidence() {
    let f = Fixture::new();
    let path = f.0.join("project/node_modules");
    fs::create_dir(&path).unwrap();
    for script in [
        "exit 2",
        "exit 1",
        "exit 0",
        "echo malformed",
        "echo warning >&2",
        r#"if [ -e "$HOME/checked" ]; then touch "$HOME/rechecked"; exit 2; fi
        touch "$HOME/checked"
        exec /usr/sbin/lsof "$@""#,
    ] {
        f.stub("lsof", script);
        let output = f
            .cli()
            .args(["trash", "--root", "project", "--path"])
            .arg(&path)
            .arg("--confirm")
            .arg(&path)
            .output()
            .unwrap();
        assert!(!output.status.success(), "{script}: {output:?}");
        assert!(path.exists());
        assert!(!f.0.join(".Trash").exists());
    }
    assert!(f.0.join("rechecked").exists());
    fs::remove_file(f.0.join("bin/lsof")).unwrap();
    let _open = fs::File::create(path.join("busy")).unwrap();
    let output = f
        .cli()
        .args(["trash", "--root", "project", "--path"])
        .arg(&path)
        .arg("--confirm")
        .arg(&path)
        .output()
        .unwrap();
    assert!(!output.status.success());
    assert!(path.join("busy").exists());
}

#[test]
fn audit_never_requests_or_prints_process_arguments() {
    let f = Fixture::new();
    f.stub("df", "exit 1");
    f.stub(
        "ps",
        r#"echo "$*" > "$HOME/fields"
echo '9899 1 ?? 03:04 100 node node --token=DEMO_ONLY'"#,
    );
    for cmd in [
        f.cli().args(["audit", "--root", "project"]),
        f.cli().args(["audit", "--root", "project", "--json"]),
        f.command("bash").args([
            concat!(env!("CARGO_MANIFEST_DIR"), "/../inventory.sh"),
            "project",
        ]),
    ] {
        let output = cmd.output().unwrap();
        assert!(!String::from_utf8_lossy(&output.stderr).contains("DEMO_ONLY"));
        let text = success(output);
        assert!(text.contains("9899") && text.contains("node"), "{text}");
        assert!(!text.contains("DEMO_ONLY"));
        let fields = f.0.join("fields");
        assert_eq!(
            fs::read_to_string(&fields).unwrap().trim(),
            "-axo pid=,ppid=,tty=,etime=,rss=,ucomm="
        );
        fs::remove_file(fields).unwrap();
    }
}
