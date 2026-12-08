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

namespace OSLMath
variable {V : Type}

/-- Any bounded path constrains both endpoints. -/
theorem bounded_endpoints {E : V → Int} {adj : V → V → Prop}
    {h : Int} {x y : V} (p : Bounded E adj h x y) :
    E x ≤ h ∧ E y ≤ h := by
  induction p with
  | refl hx => exact ⟨hx, hx⟩
  | edge _ hx hy => exact ⟨hx, hy⟩
  | join _ _ ih1 ih2 => exact ⟨ih1.1, ih2.2⟩
  | rev _ ih => exact ⟨ih.2, ih.1⟩

/-- Elementary least-witness principle on natural numbers. -/
theorem least_nat (P : Nat → Prop) (hex : ∃ k : Nat, P k) :
    ∃ k : Nat, P k ∧ ∀ j : Nat, P j → k ≤ j := by
  classical
  have aux : ∀ n : Nat, (∃ k : Nat, k ≤ n ∧ P k) →
      ∃ k : Nat, P k ∧ ∀ j : Nat, P j → k ≤ j := by
    intro n
    induction n with
    | zero =>
      intro hn
      obtain ⟨k, hk, hp⟩ := hn
      refine ⟨k, hp, ?_⟩
      intro j _
      omega
    | succ n ih =>
      intro hn
      by_cases hs : ∃ k : Nat, k ≤ n ∧ P k
      · exact ih hs
      · obtain ⟨k, hk, hp⟩ := hn
        refine ⟨k, hp, ?_⟩
        intro j hj
        by_cases hjk : k ≤ j
        · exact hjk
        · have hjn : j ≤ n := by omega
          exact False.elim (hs ⟨j, hjn, hj⟩)
  obtain ⟨n, hn⟩ := hex
  exact aux n ⟨n, Nat.le_refl n, hn⟩

/-- Every reachable pair has a least integer threshold; no finite graph
    enumeration is needed because the endpoint gives a lower bound. -/
theorem least_threshold {E : V → Int} {adj : V → V → Prop} {x y : V}
    (hex : ∃ h : Int, Bounded E adj h x y) :
    ∃ h : Int, Bounded E adj h x y ∧
      ∀ k : Int, Bounded E adj k x y → h ≤ k := by
  let P : Nat → Prop := fun n => Bounded E adj (E x + Int.ofNat n) x y
  have hp : ∃ n : Nat, P n := by
    obtain ⟨h, p⟩ := hex
    have hl := (bounded_endpoints p).1
    refine ⟨(h-E x).toNat, ?_⟩
    change Bounded E adj (E x + Int.ofNat (h-E x).toNat) x y
    have hnonneg : 0 ≤ h - E x := by omega
    have hcast : Int.ofNat (h-E x).toNat = h-E x := Int.toNat_of_nonneg hnonneg
    have he : E x + Int.ofNat (h-E x).toNat = h := by omega
    rw [he]
    exact p
  obtain ⟨n, pn, hleast⟩ := least_nat P hp
  refine ⟨E x + Int.ofNat n, pn, ?_⟩
  intro k pk
  have hl := (bounded_endpoints pk).1
  have hnonneg : 0 ≤ k - E x := by omega
  have hcast : Int.ofNat (k-E x).toNat = k-E x := Int.toNat_of_nonneg hnonneg
  have he : E x + Int.ofNat (k-E x).toNat = k := by omega
  have pq : P (k-E x).toNat := by
    change Bounded E adj (E x + Int.ofNat (k-E x).toNat) x y
    rw [he]
    exact pk
  have hn := hleast (k-E x).toNat pq
  have hncast : Int.ofNat n ≤ Int.ofNat (k-E x).toNat := Int.ofNat_le.mpr hn
  omega

/-- Least reachable energy threshold on a connected graph.
    Classical choice selects the unique least threshold; not an executable
    optimization algorithm. -/
noncomputable def minimaxHeight (E : V → Int) (adj : V → V → Prop)
    (conn : ∀ x y : V, ∃ h : Int, Bounded E adj h x y) (x y : V) : Int :=
  Classical.choose (least_threshold (conn x y))

theorem minimaxHeight_spec (E : V → Int) (adj : V → V → Prop)
    (conn : ∀ x y : V, ∃ h : Int, Bounded E adj h x y)
    (x y : V) (h : Int) :
    minimaxHeight E adj conn x y ≤ h ↔ Bounded E adj h x y := by
  have hs := Classical.choose_spec (least_threshold (conn x y))
  change Classical.choose (least_threshold (conn x y)) ≤ h ↔ Bounded E adj h x y
  exact ⟨fun hk => bounded_mono hk hs.1, fun p => hs.2 h p⟩

theorem p04_constructed_height (E : V → Int) (adj : V → V → Prop)
    (conn : ∀ x y : V, ∃ h : Int, Bounded E adj h x y)
    (e : Int) (m : V) (hem : E m = e) (hmin : ∀ x : V, e ≤ E x) :
    (((∀ a b : V, E a = e → E b = e → minimaxHeight E adj conn a b ≤ e+1) ∧
      (∀ x : V, ∃ a : V, E a = e ∧ minimaxHeight E adj conn x a ≤ E x+1)) ↔
      (∀ x y : V, minimaxHeight E adj conn x y ≤ max (E x) (E y)+1)) ∧
    ((∀ x y : V, minimaxHeight E adj conn x y ≤ max (E x) (E y)+1) ↔ C E adj e) :=
  p04_height_bridge E adj (minimaxHeight E adj conn) e m hem hmin
    (minimaxHeight_spec E adj conn)

end OSLMath

#print axioms OSLMath.least_threshold
#print axioms OSLMath.minimaxHeight_spec
#print axioms OSLMath.p04_constructed_height

namespace OSLMath
variable {V : Type}

/-- An explicit finite undirected walk, indexed by its exact peak energy.
    Walks may repeat vertices. The recursive cons adds one adjacent vertex. -/
inductive WalkPeak (E : V → Int) (adj : V → V → Prop) : V → V → Int → Prop where
  | nil (x : V) : WalkPeak E adj x x (E x)
  | cons {x y z : V} {k : Int} : (adj x y ∨ adj y x) →
      WalkPeak E adj y z k → WalkPeak E adj x z (max (E x) k)

theorem walk_peak_endpoints {E : V → Int} {adj : V → V → Prop}
    {x y : V} {k : Int} (p : WalkPeak E adj x y k) :
    E x ≤ k ∧ E y ≤ k := by
  induction p with
  | nil x => exact ⟨Int.le_refl _, Int.le_refl _⟩
  | cons _ _ ih =>
    constructor <;> omega

theorem walk_peak_join {E : V → Int} {adj : V → V → Prop}
    {x y : V} {k : Int} (p : WalkPeak E adj x y k) :
    ∀ {z : V} {l : Int}, WalkPeak E adj y z l →
      WalkPeak E adj x z (max k l) := by
  induction p with
  | nil x =>
    intro z l q
    have he := (walk_peak_endpoints q).1
    have hm : max (E x) l = l := by omega
    rw [hm]
    exact q
  | @cons x y w k ha p ih =>
    intro z l q
    have r := WalkPeak.cons ha (ih q)
    have he : max (E x) (max k l) = max (max (E x) k) l := by omega
    rw [he] at r
    exact r

theorem walk_peak_reverse {E : V → Int} {adj : V → V → Prop}
    {x y : V} {k : Int} (p : WalkPeak E adj x y k) :
    WalkPeak E adj y x k := by
  induction p with
  | nil x => exact WalkPeak.nil x
  | @cons x y z k ha p ih =>
    have hr : adj y x ∨ adj x y := ha.symm
    have edge := WalkPeak.cons hr (WalkPeak.nil (E := E) (adj := adj) x)
    have r := walk_peak_join ih edge
    have hy := (walk_peak_endpoints p).1
    have he : max k (max (E y) (E x)) = max (E x) k := by omega
    rw [he] at r
    exact r

theorem walk_peak_bounded {E : V → Int} {adj : V → V → Prop}
    {x y : V} {k : Int} (p : WalkPeak E adj x y k) :
    Bounded E adj k x y := by
  induction p with
  | nil x => exact Bounded.refl (Int.le_refl _)
  | @cons x y z k ha p ih =>
    have hy := (walk_peak_endpoints p).1
    have hx' : E x ≤ max (E x) k := by omega
    have hy' : E y ≤ max (E x) k := by omega
    have hk : k ≤ max (E x) k := by omega
    have edge : Bounded E adj (max (E x) k) x y := by
      cases ha with
      | inl h => exact Bounded.edge h hx' hy'
      | inr h => exact Bounded.rev (Bounded.edge h hy' hx')
    exact Bounded.join edge (bounded_mono hk ih)

theorem bounded_walk_peak {E : V → Int} {adj : V → V → Prop}
    {h : Int} {x y : V} (p : Bounded E adj h x y) :
    ∃ k : Int, k ≤ h ∧ WalkPeak E adj x y k := by
  induction p with
  | @refl x hx => exact ⟨E x, hx, WalkPeak.nil x⟩
  | @edge x y ha hx hy =>
    refine ⟨max (E x) (E y), ?_, WalkPeak.cons (Or.inl ha) (WalkPeak.nil y)⟩
    omega
  | join _ _ ih1 ih2 =>
    obtain ⟨k, hk, pk⟩ := ih1
    obtain ⟨l, hl, pl⟩ := ih2
    exact ⟨max k l, by omega, walk_peak_join pk pl⟩
  | rev _ ih =>
    obtain ⟨k, hk, pk⟩ := ih
    exact ⟨k, hk, walk_peak_reverse pk⟩

theorem bounded_iff_finite_walk {E : V → Int} {adj : V → V → Prop}
    {h : Int} {x y : V} :
    Bounded E adj h x y ↔ ∃ k : Int, k ≤ h ∧ WalkPeak E adj x y k := by
  constructor
  · exact bounded_walk_peak
  · intro p
    obtain ⟨k, hk, pk⟩ := p
    exact bounded_mono hk (walk_peak_bounded pk)

/-- The minimax height is attained by a finite walk and is a lower bound
    for the peak of every finite walk between the same endpoints. -/
theorem minimaxHeight_attained_walk (E : V → Int) (adj : V → V → Prop)
    (conn : ∀ x y : V, ∃ h : Int, Bounded E adj h x y) (x y : V) :
    WalkPeak E adj x y (minimaxHeight E adj conn x y) ∧
      ∀ k : Int, WalkPeak E adj x y k → minimaxHeight E adj conn x y ≤ k := by
  have lower : ∀ k : Int, WalkPeak E adj x y k → minimaxHeight E adj conn x y ≤ k := by
    intro k p
    exact (minimaxHeight_spec E adj conn x y k).2 (walk_peak_bounded p)
  have p := (minimaxHeight_spec E adj conn x y (minimaxHeight E adj conn x y)).1 (Int.le_refl _)
  obtain ⟨k, hk, pk⟩ := bounded_walk_peak p
  have hl := lower k pk
  have he : k = minimaxHeight E adj conn x y := by omega
  rw [he] at pk
  exact ⟨pk, lower⟩

end OSLMath

#print axioms OSLMath.bounded_iff_finite_walk
#print axioms OSLMath.minimaxHeight_attained_walk
