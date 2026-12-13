import ShortestPath.GroupCost

namespace GroupedShortestPath

variable {Vertex : Type}

def bit (choice : Bool) : Nat := if choice then 1 else 0

/-- For each source edge, the two shared colors each appear once on the
reference path. The candidate uses one shared arc per endpoint. -/
def sharedGapAt (lo hi : Int) (assignment : Vertex → Bool) (edge : Vertex × Vertex) : Int :=
  let u := assignment edge.1
  let v := assignment edge.2
  groupCost lo hi ((bit (!u) : Int) + (bit v : Int) - 1) +
    groupCost lo hi ((bit u : Int) + (bit (!v) : Int) - 1)

def sharedGap (assignment : Vertex → Bool) (edge : Vertex × Vertex) : Int :=
  sharedGapAt 1 3 assignment edge

def cutIndicator (assignment : Vertex → Bool) (edge : Vertex × Vertex) : Int :=
  if assignment edge.1 = assignment edge.2 then 0 else 1

theorem sharedGapAt_eq (lo hi : Int) (assignment : Vertex → Bool) (edge : Vertex × Vertex) :
    sharedGapAt lo hi assignment edge = (lo - hi) * cutIndicator assignment edge := by
  cases hu : assignment edge.1 <;> cases hv : assignment edge.2 <;>
    simp [sharedGapAt, cutIndicator, hu, hv, bit, groupCost, endpoint] <;> omega

theorem sharedGap_eq_neg_twice_cut (assignment : Vertex → Bool) (edge : Vertex × Vertex) :
    sharedGap assignment edge = -2 * cutIndicator assignment edge := by
  simpa [sharedGap] using sharedGapAt_eq 1 3 assignment edge

def cutSize (assignment : Vertex → Bool) (edges : List (Vertex × Vertex)) : Int :=
  (edges.map (cutIndicator assignment)).sum

theorem sharedGap_sum (assignment : Vertex → Bool) (edges : List (Vertex × Vertex)) :
    (edges.map (sharedGap assignment)).sum = -2 * cutSize assignment edges := by
  induction edges with
  | nil => simp [cutSize]
  | cons edge tail ih =>
      simp only [cutSize, List.map_cons, List.sum_cons] at ih ⊢
      rw [sharedGap_eq_neg_twice_cut, ih]
      omega

/-- At radius 1/2 the scaled multipliers are 1 and 3. The reference and
candidate each use twice as many shared arcs as there are source edges.
Their remaining arcs have private groups. This is the affine gap expression
of the Max-Cut construction. -/
def doubledGap (assignment : Vertex → Bool) (edges : List (Vertex × Vertex))
    (referenceLength candidateLength : Int) : Int :=
  let sharedArcs := 2 * (edges.length : Int)
  (candidateLength - sharedArcs) - 3 * (referenceLength - sharedArcs) +
    (edges.map (sharedGap assignment)).sum

theorem doubledGap_eq (assignment : Vertex → Bool) (edges : List (Vertex × Vertex))
    (referenceLength candidateLength : Int) :
    doubledGap assignment edges referenceLength candidateLength =
      candidateLength - 3 * referenceLength + 4 * (edges.length : Int) -
        2 * cutSize assignment edges := by
  unfold doubledGap
  dsimp only
  rw [sharedGap_sum]
  omega

theorem tiesOrBeats_iff_cut (assignment : Vertex → Bool) (edges : List (Vertex × Vertex))
    (referenceLength threshold : Int) :
    doubledGap assignment edges referenceLength
      (3 * referenceLength - 4 * (edges.length : Int) + 2 * threshold) ≤ 0 ↔
      threshold ≤ cutSize assignment edges := by
  rw [doubledGap_eq]
  omega

theorem beats_iff_cut (assignment : Vertex → Bool) (edges : List (Vertex × Vertex))
    (referenceLength threshold : Int) :
    doubledGap assignment edges referenceLength
      (3 * referenceLength - 4 * (edges.length : Int) + 2 * threshold - 1) < 0 ↔
      threshold ≤ cutSize assignment edges := by
  rw [doubledGap_eq]
  omega

theorem has_tie_or_beat_iff_has_cut (edges : List (Vertex × Vertex))
    (referenceLength threshold : Int) :
    (∃ assignment : Vertex → Bool, doubledGap assignment edges referenceLength
      (3 * referenceLength - 4 * (edges.length : Int) + 2 * threshold) ≤ 0) ↔
    ∃ assignment : Vertex → Bool, threshold ≤ cutSize assignment edges := by
  constructor
  · rintro ⟨assignment, hasTie⟩
    exact ⟨assignment, (tiesOrBeats_iff_cut assignment edges referenceLength threshold).mp hasTie⟩
  · rintro ⟨assignment, isCut⟩
    exact ⟨assignment, (tiesOrBeats_iff_cut assignment edges referenceLength threshold).mpr isCut⟩

def scaledGap (lo hi : Int) (assignment : Vertex → Bool) (edges : List (Vertex × Vertex))
    (referenceLength candidateLength : Int) : Int :=
  let sharedArcs := 2 * (edges.length : Int)
  lo * (candidateLength - sharedArcs) - hi * (referenceLength - sharedArcs) +
    (edges.map (sharedGapAt lo hi assignment)).sum

theorem scaledGap_eq (lo hi : Int) (assignment : Vertex → Bool) (edges : List (Vertex × Vertex))
    (referenceLength candidateLength : Int) :
    scaledGap lo hi assignment edges referenceLength candidateLength =
      lo * candidateLength - hi * referenceLength +
        (hi - lo) * (2 * (edges.length : Int) - cutSize assignment edges) := by
  have sharedSum (es : List (Vertex × Vertex)) :
      (es.map (sharedGapAt lo hi assignment)).sum = (lo - hi) * cutSize assignment es := by
    induction es with
    | nil => simp [cutSize]
    | cons edge tail ih =>
        simp only [cutSize, List.map_cons, List.sum_cons] at ih ⊢
        rw [sharedGapAt_eq, ih, Int.mul_add]
  unfold scaledGap
  dsimp only
  rw [sharedSum]
  simp only [Int.mul_sub, Int.sub_mul]
  omega

theorem scaledGap_of_padding (lo hi : Int) (assignment : Vertex → Bool)
    (edges : List (Vertex × Vertex)) (referenceLength candidateLength threshold shift : Int)
    (padding : lo * candidateLength - hi * referenceLength +
      (hi - lo) * (2 * (edges.length : Int) - threshold) = -shift) :
    scaledGap lo hi assignment edges referenceLength candidateLength =
      (hi - lo) * (threshold - cutSize assignment edges) - shift := by
  rw [scaledGap_eq]
  simp only [Int.mul_sub, Int.sub_mul] at padding ⊢
  omega

theorem positiveScale_weak_iff (d threshold cut : Int) (positive : 0 < d) :
    d * (threshold - cut) ≤ 0 ↔ threshold ≤ cut := by
  constructor
  · intro gap
    by_cases reaches : threshold ≤ cut
    · exact reaches
    · have := Int.mul_pos positive (show 0 < threshold - cut by omega)
      omega
  · intro reaches
    exact Int.mul_nonpos_of_nonneg_of_nonpos (by omega) (by omega)

theorem positiveScale_strict_iff (d threshold cut shift : Int) (shiftPositive : 0 < shift)
    (shiftBound : shift ≤ d) : d * (threshold - cut) - shift < 0 ↔ threshold ≤ cut := by
  constructor
  · intro gap
    by_cases reaches : threshold ≤ cut
    · exact reaches
    · have bound := Int.mul_le_mul_of_nonneg_left (show 1 ≤ threshold - cut by omega)
        (show 0 ≤ d by omega)
      rw [Int.mul_one] at bound
      omega
  · intro reaches
    have bound : d * (threshold - cut) ≤ 0 :=
      (positiveScale_weak_iff d threshold cut (by omega)).mpr reaches
    omega

#print axioms has_tie_or_beat_iff_has_cut
#print axioms beats_iff_cut
#print axioms scaledGap_of_padding
#print axioms positiveScale_weak_iff
#print axioms positiveScale_strict_iff

end GroupedShortestPath
