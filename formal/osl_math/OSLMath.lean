import Std

set_option autoImplicit false

namespace OSLMath
variable {V : Type}

/-- Undirected reachability with every vertex below the integer threshold.
    Constructors are reflexivity, a bounded edge, concatenation and reversal. -/
inductive Bounded (E : V → Int) (adj : V → V → Prop) (h : Int) : V → V → Prop where
  | refl {x : V} : E x ≤ h → Bounded E adj h x x
  | edge {x y : V} : adj x y → E x ≤ h → E y ≤ h → Bounded E adj h x y
  | join {x y z : V} : Bounded E adj h x y → Bounded E adj h y z → Bounded E adj h x z
  | rev {x y : V} : Bounded E adj h x y → Bounded E adj h y x

theorem bounded_mono {E : V → Int} {adj : V → V → Prop}
    {h k : Int} (hk : h ≤ k) {x y : V} (p : Bounded E adj h x y) :
    Bounded E adj k x y := by
  induction p with
  | refl hx => exact Bounded.refl (Int.le_trans hx hk)
  | edge ha hx hy => exact Bounded.edge ha (Int.le_trans hx hk) (Int.le_trans hy hk)
  | join _ _ ih1 ih2 => exact Bounded.join ih1 ih2
  | rev _ ih => exact Bounded.rev ih

def A (E : V → Int) (adj : V → V → Prop) (e : Int) : Prop :=
  (∀ a b : V, E a = e → E b = e → Bounded E adj (e+1) a b) ∧
  (∀ x : V, ∃ a : V, E a = e ∧ Bounded E adj (E x+1) x a)

def B (E : V → Int) (adj : V → V → Prop) : Prop :=
  ∀ x y : V, Bounded E adj (max (E x) (E y)+1) x y

def C (E : V → Int) (adj : V → V → Prop) (e : Int) : Prop :=
  ∀ h : Int, e ≤ h → ∀ x y : V, E x ≤ h → E y ≤ h → Bounded E adj (h+1) x y

theorem a_to_b (E : V → Int) (adj : V → V → Prop) (e : Int)
    (hmin : ∀ x : V, e ≤ E x) (ha : A E adj e) : B E adj := by
  intro x y
  obtain ⟨a, hea, pxa⟩ := ha.2 x
  obtain ⟨b, heb, pyb⟩ := ha.2 y
  have pab := ha.1 a b hea heb
  have hx : E x + 1 ≤ max (E x) (E y) + 1 := by omega
  have hy : E y + 1 ≤ max (E x) (E y) + 1 := by omega
  have hm : e + 1 ≤ max (E x) (E y) + 1 := by
    have h := hmin x
    omega
  exact Bounded.join (bounded_mono hx pxa)
    (Bounded.join (bounded_mono hm pab) (Bounded.rev (bounded_mono hy pyb)))

theorem b_to_a (E : V → Int) (adj : V → V → Prop) (e : Int)
    (m : V) (hem : E m = e) (hmin : ∀ x : V, e ≤ E x)
    (hb : B E adj) : A E adj e := by
  constructor
  · intro a b hea heb
    have p := hb a b
    have he : max (E a) (E b) + 1 = e + 1 := by omega
    rw [he] at p
    exact p
  · intro x
    refine ⟨m, hem, ?_⟩
    have p := hb x m
    have h := hmin x
    have he : max (E x) (E m) + 1 = E x + 1 := by omega
    rw [he] at p
    exact p

theorem b_to_c (E : V → Int) (adj : V → V → Prop) (e : Int)
    (hb : B E adj) : C E adj e := by
  intro h _ x y hx hy
  have hk : max (E x) (E y) + 1 ≤ h + 1 := by omega
  exact bounded_mono hk (hb x y)

theorem c_to_b (E : V → Int) (adj : V → V → Prop) (e : Int)
    (hmin : ∀ x : V, e ≤ E x) (hc : C E adj e) : B E adj := by
  intro x y
  have h := hmin x
  have hm : e ≤ max (E x) (E y) := by omega
  have hx : E x ≤ max (E x) (E y) := by omega
  have hy : E y ≤ max (E x) (E y) := by omega
  exact hc (max (E x) (E y)) hm x y hx hy

/-- P04 in bounded-reachability semantics. An attained global minimum is
    explicit, so finiteness and connectivity are not needed as premises. -/
theorem p04_equivalence (E : V → Int) (adj : V → V → Prop) (e : Int)
    (m : V) (hem : E m = e) (hmin : ∀ x : V, e ≤ E x) :
    (A E adj e ↔ B E adj) ∧ (B E adj ↔ C E adj e) := by
  exact ⟨⟨a_to_b E adj e hmin, b_to_a E adj e m hem hmin⟩,
    ⟨b_to_c E adj e, c_to_b E adj e hmin⟩⟩

/-- The height formulation follows if H is proved to characterize bounded
    reachability. This hypothesis is explicit; existence of H is separate. -/
theorem p04_height_bridge (E : V → Int) (adj : V → V → Prop)
    (height : V → V → Int) (e : Int) (m : V) (hem : E m = e)
    (hmin : ∀ x : V, e ≤ E x)
    (hspec : ∀ (x y : V) (h : Int), height x y ≤ h ↔ Bounded E adj h x y) :
    (((∀ a b : V, E a = e → E b = e → height a b ≤ e+1) ∧
      (∀ x : V, ∃ a : V, E a = e ∧ height x a ≤ E x+1)) ↔
      (∀ x y : V, height x y ≤ max (E x) (E y)+1)) ∧
    ((∀ x y : V, height x y ≤ max (E x) (E y)+1) ↔ C E adj e) := by
  simpa only [hspec, A, B] using p04_equivalence E adj e m hem hmin

end OSLMath

#print axioms OSLMath.p04_equivalence
#print axioms OSLMath.p04_height_bridge
