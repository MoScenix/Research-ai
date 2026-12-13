import Std

namespace ShortestPath.FrontierCut

/-- A two-tail group is active at rank `cut` precisely when its tails
lie on opposite sides of the cut. The right side includes rank `cut`. -/
theorem two_tail_group_crosses (left right cut : Nat) :
    (min left right < cut ∧ cut ≤ max left right) ↔
      (left < cut ∧ cut ≤ right) ∨ (right < cut ∧ cut ≤ left) := by
  by_cases order : left ≤ right
  · rw [Nat.min_eq_left order, Nat.max_eq_right order]
    omega
  · have reverseOrder : right ≤ left := by omega
    rw [Nat.min_eq_right reverseOrder, Nat.max_eq_left reverseOrder]
    omega

variable {Vertex : Type}

/-- An expanded order uses `none` for auxiliary vertices. -/
def projection (order : List (Option Vertex)) : List Vertex :=
  order.filterMap id

theorem projection_of_prefix (order : List (Option Vertex)) (length : Nat) :
    projection (order.take length) =
      (projection order).take (projection (order.take length)).length := by
  induction order generalizing length with
  | nil => simp [projection]
  | cons first rest ih =>
      cases length with
      | zero => simp [projection]
      | succ length =>
          cases first with
          | none => simpa [projection] using ih length
          | some vertex =>
              simp only [List.take_succ_cons, projection, List.filterMap_cons,
                id, List.length_cons]
              exact congrArg (vertex :: ·) (ih length)

theorem every_projected_prefix_has_cut (order : List (Option Vertex)) (length : Nat)
    (within : length ≤ (projection order).length) :
    ∃ cut, cut ≤ order.length ∧ (projection (order.take cut)).length = length := by
  induction order generalizing length with
  | nil =>
      have empty : length = 0 := by simpa [projection] using within
      subst length
      exact ⟨0, by simp [projection]⟩
  | cons first rest ih =>
      cases length with
      | zero => exact ⟨0, by simp [projection]⟩
      | succ length =>
          cases first with
          | none =>
              obtain ⟨cut, bounded, reached⟩ := ih (length + 1) (by simpa [projection] using within)
              refine ⟨cut + 1, ?_, ?_⟩
              · simpa using Nat.succ_le_succ bounded
              · simpa [projection] using reached
          | some vertex =>
              have smaller : length ≤ (projection rest).length := by
                simp only [projection, List.filterMap_cons, id, List.length_cons] at within
                exact Nat.le_of_succ_le_succ within
              obtain ⟨cut, bounded, reached⟩ := ih length smaller
              refine ⟨cut + 1, ?_, ?_⟩
              · simpa using Nat.succ_le_succ bounded
              · simpa [projection] using congrArg Nat.succ reached

variable [DecidableEq Vertex]

def cutSize (edges : List (Vertex × Vertex)) (front : List Vertex) : Nat :=
  (edges.filter fun edge =>
    decide ((edge.1 ∈ front ∧ edge.2 ∉ front) ∨ (edge.2 ∈ front ∧ edge.1 ∉ front))).length

private theorem mem_prefix_iff_rank (order : List (Option Vertex)) (item : Option Vertex)
    (cut : Nat) (within : cut ≤ order.length) :
    item ∈ order.take cut ↔ order.idxOf item < cut := by
  induction order generalizing cut with
  | nil =>
      have empty : cut = 0 := by simpa using within
      subst cut
      simp
  | cons first rest ih =>
      cases cut with
      | zero => simp
      | succ cut =>
          have smaller : cut ≤ rest.length := Nat.le_of_succ_le_succ within
          by_cases same : first = item
          · subst item
            simp
          · rw [List.take_succ_cons, List.mem_cons, List.idxOf_cons]
            simp [same, Ne.symm same, ih cut smaller]

private theorem projected_mem_iff_rank (order : List (Option Vertex)) (item : Vertex)
    (cut : Nat) (within : cut ≤ order.length) :
    item ∈ projection (order.take cut) ↔ order.idxOf (some item) < cut := by
  simpa [projection] using mem_prefix_iff_rank order (some item) cut within

def activeSize (edges : List (Vertex × Vertex)) (order : List (Option Vertex)) (cut : Nat) : Nat :=
  (edges.filter fun edge =>
    let left := order.idxOf (some edge.1)
    let right := order.idxOf (some edge.2)
    decide (min left right < cut ∧ cut ≤ max left right)).length

theorem active_size_eq_cut_size (edges : List (Vertex × Vertex)) (order : List (Option Vertex))
    (cut : Nat) (within : cut ≤ order.length) :
    activeSize edges order cut = cutSize edges (projection (order.take cut)) := by
  unfold activeSize cutSize
  apply congrArg List.length
  apply List.filter_congr
  intro edge _
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq, two_tail_group_crosses, projected_mem_iff_rank order _ cut within]
  omega

/-- Inserting auxiliary vertices repeats or adds empty/full prefix cuts;
it preserves every possible upper threshold on the maximum cut size. -/
theorem cutoff_equivalent_after_projection
    (order : List (Option Vertex)) (edges : List (Vertex × Vertex)) (bound : Nat) :
    (∀ cut ≤ order.length, cutSize edges (projection (order.take cut)) ≤ bound) ↔
      (∀ length ≤ (projection order).length,
        cutSize edges ((projection order).take length) ≤ bound) := by
  constructor
  · intro expanded length within
    obtain ⟨cut, bounded, reached⟩ := every_projected_prefix_has_cut order length within
    have projected := projection_of_prefix order cut
    rw [reached] at projected
    rw [← projected]
    exact expanded cut bounded
  · intro projected cut _
    have within : (projection (order.take cut)).length ≤ (projection order).length := by
      have same := congrArg List.length (projection_of_prefix order cut)
      simp only [List.length_take] at same
      omega
    rw [projection_of_prefix order cut]
    exact projected _ within

/-- For any expanded order, the frontier-width decision at every threshold
is equivalent to the cutwidth decision for its projected vertex order. -/
theorem frontier_bound_iff_cutwidth_bound
    (order : List (Option Vertex)) (edges : List (Vertex × Vertex)) (bound : Nat) :
    (∀ cut ≤ order.length, activeSize edges order cut ≤ bound) ↔
      (∀ length ≤ (projection order).length,
        cutSize edges ((projection order).take length) ≤ bound) := by
  have eachCut : (∀ cut ≤ order.length, activeSize edges order cut ≤ bound) ↔
      (∀ cut ≤ order.length, cutSize edges (projection (order.take cut)) ≤ bound) := by
    constructor
    · intro expanded cut within
      rw [← active_size_eq_cut_size edges order cut within]
      exact expanded cut within
    · intro projected cut within
      rw [active_size_eq_cut_size edges order cut within]
      exact projected cut within
  exact eachCut.trans (cutoff_equivalent_after_projection order edges bound)

#print axioms two_tail_group_crosses
#print axioms active_size_eq_cut_size
#print axioms frontier_bound_iff_cutwidth_bound

end ShortestPath.FrontierCut
