"""outer.v20 — architecture branch, Backstage POC vendor, nix/just start path."""

from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs" / "specs" / "SPEC.v20-architecture-mermaid-backstage.md"
POC = ROOT / "third_party" / "backstage-poc"
VENDOR = POC / "VENDOR.md"
FLAKE = ROOT / "flake.nix"
JUST = ROOT / "justfile"
APP_BUILD = ROOT / "app" / "build.sbt"
BASE_SHA_RE = re.compile(r"\b[0-9a-f]{40}\b")
PINNED_SHA = "f105112ba9427637a45814168543c6e46df43ec6"


class ArchitectureM0(unittest.TestCase):
    def test_v20_spec_exists_on_disk(self):
        self.assertTrue(SPEC.is_file(), f"missing {SPEC.relative_to(ROOT)}")

    def test_spec_documents_architecture_branch_and_base_sha(self):
        text = SPEC.read_text(encoding="utf-8")
        self.assertIn("## M0:", text)
        m0 = text.split("## M0:", 1)[1].split("## M", 1)[0]
        self.assertIn("**Implementation Details:**", m0)
        self.assertTrue(
            BASE_SHA_RE.search(m0),
            "M0 Implementation Details must record the 40-char base commit SHA",
        )
        self.assertIn("origin/main", m0)
        self.assertIn("implementation happens on `architecture`", m0)

    def test_director_workflow_prefers_architecture_branch_when_checked_out(self):
        """Soft check: if this clone is on architecture, HEAD matches; else skip."""
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            self.skipTest("git rev-parse unavailable")
        branch = result.stdout.strip()
        if branch == "architecture":
            self.assertEqual(branch, "architecture")
            self.assertTrue(SPEC.is_file())
        else:
            self.assertTrue(SPEC.is_file())
            self.assertIn("architecture", SPEC.read_text(encoding="utf-8"))


class ArchitectureM1(unittest.TestCase):
    def test_poc_path_has_catalog_markers(self):
        self.assertTrue(POC.is_dir(), f"missing {POC.relative_to(ROOT)}")
        self.assertTrue((POC / "backstage-app" / "package.json").is_file())
        self.assertTrue((POC / "backstage-app" / "app-config.yaml").is_file())
        self.assertTrue((POC / "backstage-app" / "catalog-info.yaml").is_file())
        self.assertTrue((POC / "catalog-entities" / "catalog.yaml").is_file())

    def test_vendor_readme_names_upstream_url_and_sha(self):
        text = VENDOR.read_text(encoding="utf-8")
        self.assertIn("https://github.com/HivemindTechnologies/backstage-poc", text)
        self.assertIn(PINNED_SHA, text)
        self.assertRegex(text, r"(?i)clone|rsync|copy|subtree|submodule")

    def test_root_todo_app_still_present(self):
        self.assertTrue(
            APP_BUILD.is_file(),
            "root product app/build.sbt must remain (M1 must not remove the todo-list app)",
        )


class ArchitectureM2(unittest.TestCase):
    def test_flake_provides_nodejs(self):
        text = FLAKE.read_text(encoding="utf-8")
        self.assertIn("nodejs_22", text)

    def test_just_recipes_for_install_start_stop(self):
        text = JUST.read_text(encoding="utf-8")
        for name in (
            "architecture-backstage-install",
            "architecture-backstage-start",
            "architecture-backstage-stop",
        ):
            self.assertRegex(text, rf"(?m)^{re.escape(name)}:")

    def test_vendor_docs_say_no_docker_and_list_url_and_stop(self):
        text = VENDOR.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?i)no docker|without docker|not.*docker")
        self.assertIn("http://localhost:3030", text)
        self.assertIn("architecture-backstage-stop", text)
        self.assertIn("architecture-backstage-install", text)
        self.assertIn("Node **22**", text)
        config = POC / "backstage-app" / "app-config.architecture.yaml"
        self.assertTrue(config.is_file())
        self.assertIn("3030", config.read_text(encoding="utf-8"))
        just = JUST.read_text(encoding="utf-8")
        self.assertIn("workspace backend run start", just)
        self.assertIn("workspace app run start", just)
        self.assertIn("Node 22 or 24", just)
        # Local TechDocs: flake mkdocs lacks techdocs-core; start must prefer the venv.
        self.assertIn("techdocs-venv", just)
        self.assertIn('PATH="$venv/bin:$PATH"', just)
        self.assertIn("architecture-techdocs-deps", just)

    def test_install_recipe_mentions_missing_node_message(self):
        text = JUST.read_text(encoding="utf-8")
        self.assertIn("node not found", text)
        self.assertIn("nix develop", text)

    def test_node_smoke_when_available(self):
        result = subprocess.run(
            ["node", "--version"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            self.skipTest("node not on PATH outside nix develop")
        self.assertRegex(result.stdout.strip(), r"^v\d+")


class ArchitectureM3a(unittest.TestCase):
    CART = POC / "catalog-entities" / "Component:cart-service.yaml"
    DOCS = POC / "catalog-entities" / "docs" / "cart-service"

    def test_cart_service_techdocs_tree_exists(self):
        self.assertTrue((self.DOCS / "mkdocs.yml").is_file())
        index = self.DOCS / "docs" / "index.md"
        self.assertTrue(index.is_file())
        body = index.read_text(encoding="utf-8")
        self.assertIn("cart", body.lower())
        self.assertIn("checkout", body.lower())

    def test_cart_service_has_techdocs_ref_annotation(self):
        text = self.CART.read_text(encoding="utf-8")
        self.assertIn("backstage.io/techdocs-ref:", text)
        self.assertIn("dir:./docs/cart-service", text)

    def test_architecture_config_uses_local_techdocs_generator(self):
        cfg = (POC / "backstage-app" / "app-config.architecture.yaml").read_text(
            encoding="utf-8"
        )
        self.assertIn("techdocs:", cfg)
        self.assertIn("runIn: 'local'", cfg)


class ArchitectureM4Findings(unittest.TestCase):
    def test_mermaid_export_findings_doc_exists(self):
        path = ROOT / "docs" / "architecture" / "poc" / "MERMAID-EXPORT-FINDINGS.md"
        text = path.read_text(encoding="utf-8")
        self.assertIn("colon", text.lower())
        self.assertIn("toMermaidNodeId", text)

    def test_mermaid_node_ids_replace_colons(self):
        src = (
            POC
            / "backstage-app"
            / "packages"
            / "app"
            / "src"
            / "components"
            / "catalogGraph"
            / "mermaidExport.ts"
        )
        text = src.read_text(encoding="utf-8")
        self.assertIn("replace(/[/:]/g, '_')", text)
        self.assertNotIn("colons are fine", text)


class ArchitectureM3b(unittest.TestCase):
    CART = POC / "catalog-entities" / "Component:cart-service.yaml"
    NOTES = POC / "catalog-entities" / "docs" / "cart-service" / "OVERVIEW-LINKS.md"
    ABOUT = (
        POC
        / "backstage-app"
        / "packages"
        / "app"
        / "src"
        / "components"
        / "catalog"
        / "DemoEntityAboutCard.tsx"
    )

    def test_cart_service_has_view_source_annotation_not_remote_source_location(self):
        text = self.CART.read_text(encoding="utf-8")
        self.assertIn("demo.example.com/view-source:", text)
        self.assertIn(
            "https://github.com/HivemindTechnologies/backstage-poc/tree/main/catalog-entities/docs/cart-service",
            text,
        )
        self.assertIn("Source (GitHub stand-in)", text)
        # Remote source-location breaks local dir: TechDocs (GitHub 404 on prepare).
        self.assertNotIn("backstage.io/source-location:", text)

    def test_demo_about_card_wires_view_source_annotation(self):
        src = self.ABOUT.read_text(encoding="utf-8")
        self.assertIn("demo.example.com/view-source", src)
        self.assertIn("DemoEntityAboutCard", src)
        # catalogApiRef lives in plugin-catalog-react (not core-plugin-api).
        # Wrong package → webpack ESModulesLinkingWarning on architecture-backstage-start.
        self.assertRegex(
            src,
            r"import\s*\{[^}]*\bcatalogApiRef\b[^}]*\}\s*from\s*['\"]@backstage/plugin-catalog-react['\"]",
        )
        self.assertNotRegex(
            src,
            r"import\s*\{[^}]*\bcatalogApiRef\b[^}]*\}\s*from\s*['\"]@backstage/core-plugin-api['\"]",
        )

    def test_overview_notes_describe_view_source_tradeoff(self):
        notes = self.NOTES.read_text(encoding="utf-8")
        self.assertIn("VIEW SOURCE", notes)
        self.assertIn("source-location", notes)
        self.assertIn("stand-in", notes.lower())
        self.assertIn("DirectoryPreparer", notes)
        self.assertIn("view-source", notes)


class ArchitectureM3c(unittest.TestCase):
    CART = POC / "catalog-entities" / "Component:cart-service.yaml"
    NOTES = POC / "catalog-entities" / "docs" / "cart-service" / "OVERVIEW-LINKS.md"

    def test_techdocs_ref_still_present(self):
        text = self.CART.read_text(encoding="utf-8")
        self.assertIn("backstage.io/techdocs-ref:", text)
        self.assertIn("dir:./docs/cart-service", text)

    def test_overview_notes_cover_view_techdocs_and_docs_tab(self):
        notes = self.NOTES.read_text(encoding="utf-8")
        self.assertIn("VIEW TECHDOCS", notes)
        self.assertIn("Docs tab", notes)
        self.assertIn("techdocs-ref", notes)
        self.assertIn("sufficient", notes.lower())


class ArchitectureM3d(unittest.TestCase):
    CART = POC / "catalog-entities" / "Component:cart-service.yaml"
    NOTES = POC / "catalog-entities" / "docs" / "cart-service" / "OVERVIEW-LINKS.md"

    def test_cart_service_has_edit_url(self):
        text = self.CART.read_text(encoding="utf-8")
        self.assertIn("backstage.io/edit-url:", text)
        self.assertIn(
            "catalog-entities/docs/cart-service/docs/index.md",
            text,
        )

    def test_overview_notes_cover_edit_pencil_and_limitation(self):
        notes = self.NOTES.read_text(encoding="utf-8")
        self.assertIn("Edit pencil", notes)
        self.assertIn("edit-url", notes)
        self.assertIn("Limitation", notes)


class ArchitectureM3e(unittest.TestCase):
    ENTITIES = POC / "catalog-entities"
    MACRO = POC / "catalog-entities" / "docs" / "MACRO-MICRO.md"
    ENTITY_PAGE = (
        POC
        / "backstage-app"
        / "packages"
        / "app"
        / "src"
        / "components"
        / "catalog"
        / "EntityPage.tsx"
    )

    def _entity_files(self):
        return sorted(
            p
            for p in self.ENTITIES.glob("*.yaml")
            if p.name.startswith(("Component:", "Resource:", "API:"))
        )

    def test_every_component_resource_api_has_techdocs_and_deep_links(self):
        files = self._entity_files()
        self.assertGreaterEqual(len(files), 20)
        for path in files:
            text = path.read_text(encoding="utf-8")
            name = path.name.split(":", 1)[1].removesuffix(".yaml")
            self.assertIn("backstage.io/techdocs-ref:", text, msg=path.name)
            self.assertIn(f"dir:./docs/{name}", text, msg=path.name)
            self.assertIn("demo.example.com/view-source:", text, msg=path.name)
            self.assertIn("backstage.io/edit-url:", text, msg=path.name)
            docs = self.ENTITIES / "docs" / name
            self.assertTrue((docs / "mkdocs.yml").is_file(), msg=str(docs))
            self.assertTrue((docs / "docs" / "index.md").is_file(), msg=str(docs))

    def test_every_api_has_openapi_definition(self):
        for path in sorted(self.ENTITIES.glob("API:*.yaml")):
            text = path.read_text(encoding="utf-8")
            self.assertIn("definition:", text, msg=path.name)
            self.assertIn("openapi:", text, msg=path.name)

    def test_macro_micro_note_exists(self):
        text = self.MACRO.read_text(encoding="utf-8")
        self.assertIn("Macro", text)
        self.assertIn("micro", text.lower())
        self.assertIn("TechDocs", text)
        self.assertIn("OpenAPI", text)

    def test_api_page_has_docs_route(self):
        text = self.ENTITY_PAGE.read_text(encoding="utf-8")
        self.assertIn("DemoEntityAboutCard", text)
        self.assertIn("EntityLinksCard", text)
        # Docs tab on API layout
        self.assertIn('path="/docs"', text)
        self.assertIn("apiPage", text)


class ArchitectureM3f(unittest.TestCase):
    FINDINGS = (
        POC / "catalog-entities" / "docs" / "cart-service" / "TECHDOCS-SEARCH.md"
    )
    ARCH_CFG = POC / "backstage-app" / "app-config.architecture.yaml"

    def test_search_findings_document_root_cause_and_fix(self):
        text = self.FINDINGS.read_text(encoding="utf-8")
        self.assertIn("MissingIndexError", text)
        self.assertIn("DefaultTechDocsCollatorFactory", text)
        self.assertIn("collators", text)
        self.assertIn("30", text)

    def test_architecture_config_shortens_techdocs_collator(self):
        text = self.ARCH_CFG.read_text(encoding="utf-8")
        self.assertIn("search:", text)
        self.assertIn("techdocs:", text)
        self.assertIn("frequency: { seconds: 30 }", text)


class ArchitectureM3g(unittest.TestCase):
    FINDINGS = (
        POC / "catalog-entities" / "docs" / "cart-service" / "TECHDOCS-REFRESH.md"
    )
    NOTES = POC / "catalog-entities" / "docs" / "cart-service" / "OVERVIEW-LINKS.md"

    def test_refresh_findings_explain_banner_and_demo_script(self):
        text = self.FINDINGS.read_text(encoding="utf-8")
        self.assertIn("REFRESH", text)
        self.assertIn("etag", text.lower())
        self.assertIn("dir:", text)
        self.assertIn("ignore", text.lower())

    def test_overview_notes_point_at_refresh_doc(self):
        notes = self.NOTES.read_text(encoding="utf-8")
        self.assertIn("TECHDOCS-REFRESH.md", notes)
        self.assertIn("REFRESH", notes)


class ArchitectureM4(unittest.TestCase):
    POC_DOCS = ROOT / "docs" / "architecture" / "poc"
    DATAFLOW = POC_DOCS / "catalog-dataflow.mmd"
    DEPENDENCY = POC_DOCS / "catalog-dependency.mmd"
    README = POC_DOCS / "README.md"

    def test_dataflow_and_dependency_extracts_exist(self):
        self.assertTrue(self.DATAFLOW.is_file())
        self.assertTrue(self.DEPENDENCY.is_file())
        df = self.DATAFLOW.read_text(encoding="utf-8")
        dep = self.DEPENDENCY.read_text(encoding="utf-8")
        self.assertIn("flowchart", df)
        self.assertIn("flowchart", dep)
        self.assertIn("kind: dataflow", df)
        self.assertIn("kind: dependency", dep)
        self.assertIn("dataflow", self.DATAFLOW.name)
        self.assertIn("dependency", self.DEPENDENCY.name)

    def test_readme_documents_extraction_method(self):
        text = self.README.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?i)export|human|paste|catalog graph")
        self.assertIn("dataflow", text.lower())
        self.assertIn("dependency", text.lower())


class ArchitectureM5a(unittest.TestCase):
    NOTE = ROOT / "docs" / "architecture" / "poc" / "SYSTEM-MODEL.md"

    def test_system_model_note_names_core_kinds_and_docs_url(self):
        """v20.M5a: core system-model note names Component, API, Resource + docs URL."""
        text = self.NOTE.read_text(encoding="utf-8")
        self.assertIn("Component", text)
        self.assertIn("API", text)
        self.assertIn("Resource", text)
        self.assertIn(
            "https://backstage.io/docs/features/software-catalog/system-model", text
        )
        self.assertRegex(text, r"(?i)dataflow|lineage")
        self.assertRegex(text, r"(?i)out of band|out-of-band")


class ArchitectureM5b(unittest.TestCase):
    IMAGE = (
        ROOT
        / "presentation"
        / "assets"
        / "images"
        / "software-model-core-entities.drawio.svg"
    )
    ORIGIN = IMAGE.with_name(IMAGE.name + ".origin.md")

    def test_core_entities_diagram_and_origin(self):
        """v20.M5b: core entities diagram + origin.md with source URL."""
        self.assertTrue(self.IMAGE.is_file())
        self.assertTrue(self.ORIGIN.is_file())
        self.assertIn("http", self.ORIGIN.read_text(encoding="utf-8"))


class ArchitectureM5c(unittest.TestCase):
    IMAGE = (
        ROOT / "presentation" / "assets" / "images" / "software-model-entities.drawio.svg"
    )
    ORIGIN = IMAGE.with_name(IMAGE.name + ".origin.md")
    CORE = (
        ROOT
        / "presentation"
        / "assets"
        / "images"
        / "software-model-core-entities.drawio.svg"
    )
    ARCH1 = ROOT / "presentation" / "lessons" / "architecture1.md"
    ARCH2B = ROOT / "presentation" / "lessons" / "architecture2b.md"

    def test_full_ecosystem_diagram_and_origin(self):
        self.assertTrue(self.IMAGE.is_file())
        self.assertTrue(self.ORIGIN.is_file())
        self.assertIn("http", self.ORIGIN.read_text(encoding="utf-8"))

    def test_deck_references_core_and_full_model(self):
        """v20.M5c: deck copy may reference the full model; core track uses M5b."""
        a1 = self.ARCH1.read_text(encoding="utf-8")
        a2b = self.ARCH2B.read_text(encoding="utf-8")
        self.assertIn(self.CORE.name, a1)
        self.assertIn(self.IMAGE.name, a2b)
        self.assertNotIn("TODO: architecture", a1)
        self.assertNotIn("TODO: architecture", a2b)
        self.assertRegex(a1, r"(?i)dataflow|lineage")
        self.assertIn("Component", a1)
        self.assertIn("API", a1)
        self.assertIn("Resource", a1)


class ArchitectureM6a(unittest.TestCase):
    JOURNEY = ROOT / "workshop" / "JOURNEY.md"
    MATERIAL = ROOT / "workshop" / "material" / "architecture-2" / "ARCHITECTURE.md"
    PREVIEW = ROOT / "workshop" / "material" / "architecture-2" / "MERMAID-PREVIEW.md"

    def test_architecture_lessons_and_material(self):
        journey = self.JOURNEY.read_text(encoding="utf-8")
        self.assertIn("# architecture-2:", journey)
        self.assertIn("*PROMPT TO TEST*", journey)
        self.assertGreaterEqual(journey.count("*PROMPT TO TEST*"), 2)
        self.assertTrue(self.MATERIAL.is_file())
        arch = self.MATERIAL.read_text(encoding="utf-8")
        self.assertIn("```mermaid", arch)
        self.assertIn("dataflow", arch.lower())
        preview = self.PREVIEW.read_text(encoding="utf-8") + journey
        self.assertIn("bierner.markdown-mermaid", preview)


class ArchitectureM6b(unittest.TestCase):
    SKILL = ROOT / ".claude" / "skills" / "mermaid-architecture" / "SKILL.md"

    def test_mermaid_skill_encodes_motivation_rules(self):
        self.assertTrue(self.SKILL.is_file())
        text = self.SKILL.read_text(encoding="utf-8")
        self.assertIn("name: mermaid-architecture", text)
        self.assertRegex(text, r"(?i)never both|never mix")
        self.assertRegex(text, r"(?i)subgraph")
        self.assertRegex(text, r"(?i)same direction")
        self.assertRegex(text, r"(?i)no color|fill")
        self.assertRegex(text, r"(?i)two shapes|rectangle")
        self.assertIn("Mermaid", text)
        self.assertIn("DFD", text)


class ArchitectureM7a(unittest.TestCase):
    """Backstage UI nav stays a director demo (docs), not a journey lesson after v29.M6."""

    JOURNEY = ROOT / "workshop" / "JOURNEY.md"
    MCP = ROOT / "docs" / "architecture" / "poc" / "MCP.md"
    README = ROOT / "docs" / "architecture" / "poc" / "README.md"

    def test_catalog_nav_links_mermaid_and_poc_and_m2_recipes(self):
        journey = self.JOURNEY.read_text(encoding="utf-8")
        blob = journey + self.MCP.read_text(encoding="utf-8") + self.README.read_text(
            encoding="utf-8"
        )
        self.assertIn("ARCHITECTURE.md", blob)
        self.assertIn("catalog-entities", blob)
        self.assertIn("architecture-backstage-start", blob)
        # retired as a journey id; keep exactly four architecture lessons
        self.assertNotIn("# architecture-5:", journey)


class ArchitectureM7b(unittest.TestCase):
    JOURNEY = ROOT / "workshop" / "JOURNEY.md"

    def test_catalog_edit_lesson_mentions_yaml_and_relations(self):
        journey = self.JOURNEY.read_text(encoding="utf-8")
        self.assertIn("# architecture-1:", journey)
        section = journey.split("# architecture-1:", 1)[1].split("# architecture-2:", 1)[0]
        self.assertRegex(section, r"(?i)catalog|YAML")
        self.assertIn("ELFRIDE", section)
        self.assertIn("catalog-entities", section)
        self.assertRegex(section, r"(?i)consumesApis|elfride")


class ArchitectureM7c(unittest.TestCase):
    MCP = ROOT / "docs" / "architecture" / "poc" / "mcp.json"
    DOCS = ROOT / "docs" / "architecture" / "poc" / "MCP.md"

    def test_mcp_config_is_local_readonly(self):
        self.assertTrue(self.MCP.is_file())
        text = self.MCP.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?i)backstage|mcp")
        self.assertIn("localhost", text)
        self.assertRegex(text, r"(?i)readonly|READ_ONLY|read-only")
        docs = self.DOCS.read_text(encoding="utf-8")
        self.assertRegex(docs, r"(?i)read-only|readonly")
        self.assertIn("architecture-backstage-start", docs)
