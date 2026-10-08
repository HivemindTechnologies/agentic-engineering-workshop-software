// Fixture only — documents ScalaTest description embedding (outer.v26.M4 / M4b).
// Not compiled in CI; grepped by scripts/ac-bridge.
import org.scalatest.funspec.AnyFunSpec
import org.scalatest.Tag

object SpecV26 extends Tag("SPEC.v26")

class SampleAcBridge extends AnyFunSpec:
  describe("ac bridge sample") {
    it("SPEC.v26.M4.AC-happy-description-fq / SPEC.v26.M4.AC1 embeds FQ in description", SpecV26) {
      succeed
    }
  }
