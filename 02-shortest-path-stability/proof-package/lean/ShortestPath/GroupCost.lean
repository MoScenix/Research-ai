import Std

namespace GroupedShortestPath

/-- Signed path-weight differences and multipliers can be represented as
integers after clearing their respective denominators. -/
def endpoint (lo hi difference : Int) : Int :=
  if 0 ≤ difference then lo else hi

def groupCost (lo hi difference : Int) : Int :=
  endpoint lo hi difference * difference

theorem endpoint_in_interval (lo hi difference : Int) (ordered : lo ≤ hi) :
    lo ≤ endpoint lo hi difference ∧ endpoint lo hi difference ≤ hi := by
  by_cases nonnegative : 0 ≤ difference <;> simp [endpoint, nonnegative, ordered]

theorem groupCost_le (lo hi difference factor : Int)
    (lower : lo ≤ factor) (upper : factor ≤ hi) :
    groupCost lo hi difference ≤ factor * difference := by
  by_cases nonnegative : 0 ≤ difference
  · simpa [groupCost, endpoint, nonnegative] using
      Int.mul_le_mul_of_nonneg_right lower nonnegative
  · have reverseSign : 0 ≤ -difference := by omega
    have order := Int.mul_le_mul_of_nonneg_right upper reverseSign
    simp only [Int.mul_neg] at order
    simp only [groupCost, endpoint, ite_eq_right nonnegative]
    omega

theorem symmetricGroupCost (center radius difference : Int) :
    groupCost (center - radius) (center + radius) difference =
      center * difference - radius * (if 0 ≤ difference then difference else -difference) := by
  by_cases nonnegative : 0 ≤ difference
  · simp only [groupCost, endpoint, ite_eq_left nonnegative, Int.sub_mul]
  · simp only [groupCost, endpoint, ite_eq_right nonnegative, Int.add_mul, Int.mul_neg]
    omega

theorem groupCost_mono (lo hi a b : Int)
    (nonnegative : 0 ≤ lo) (ordered : lo ≤ hi) (ab : a ≤ b) :
    groupCost lo hi a ≤ groupCost lo hi b := by
  have factor := endpoint_in_interval lo hi b ordered
  have sign : 0 ≤ endpoint lo hi b := Int.le_trans nonnegative factor.1
  calc
    groupCost lo hi a ≤ endpoint lo hi b * a :=
      groupCost_le lo hi a _ factor.1 factor.2
    _ ≤ endpoint lo hi b * b := Int.mul_le_mul_of_nonneg_left ab sign
    _ = groupCost lo hi b := rfl

def pathGap (differences : List Int) (multipliers : Int → Int) : Int :=
  (differences.map fun difference => multipliers difference * difference).sum

/-- Minimizing the path gap over independently varying group multipliers can
be done simultaneously at the endpoints. The lower bound also allows a
different multiplier for each occurrence of an equal group difference. -/
theorem minimum_pathGap (lo hi : Int) (groups : List (Int × Int))
    (bounds : ∀ group ∈ groups, lo ≤ group.2 ∧ group.2 ≤ hi) :
    (groups.map fun group => groupCost lo hi group.1).sum ≤
      (groups.map fun group => group.2 * group.1).sum := by
  induction groups with
  | nil => simp
  | cons group tail ih =>
      simp only [List.map_cons, List.sum_cons]
      have head := bounds group (by simp)
      exact Int.add_le_add (groupCost_le lo hi group.1 group.2 head.1 head.2)
        (ih (fun item mem => bounds item (by simp [mem])))

theorem minimum_pathGap_attained (lo hi : Int) (differences : List Int) :
    pathGap differences (endpoint lo hi) =
      (differences.map fun difference => groupCost lo hi difference).sum := rfl

/-- When only one candidate arc can share this reference group, its weight
increment is nonnegative. This is the per-group additive shortest-path step. -/
theorem singleSharedArc_increment (lo hi referenceWeight arcWeight : Int)
    (nonnegative : 0 ≤ lo) (ordered : lo ≤ hi) (arcNonnegative : 0 ≤ arcWeight) :
    0 ≤ groupCost lo hi (arcWeight - referenceWeight) -
      groupCost lo hi (-referenceWeight) := by
  have costs := groupCost_mono lo hi (-referenceWeight) (arcWeight - referenceWeight)
    nonnegative ordered (by omega)
  omega

/-- The extra gap incurred when the reference and candidate contributions
of one group must use the same endpoint. -/
theorem sharedEndpoint_correction (lo hi referenceWeight candidateWeight : Int) :
    groupCost lo hi (candidateWeight - referenceWeight) =
      lo * candidateWeight - hi * referenceWeight +
        (hi - lo) * min candidateWeight referenceWeight := by
  by_cases order : referenceWeight ≤ candidateWeight
  · have difference : 0 ≤ candidateWeight - referenceWeight := by omega
    simp only [groupCost, endpoint, ite_eq_left difference, Int.min_eq_right order,
      Int.mul_sub, Int.sub_mul]
    omega
  · have difference : ¬ 0 ≤ candidateWeight - referenceWeight := by omega
    have reverse : candidateWeight ≤ referenceWeight := by omega
    simp only [groupCost, endpoint, ite_eq_right difference, Int.min_eq_left reverse,
      Int.mul_sub, Int.sub_mul]
    omega

theorem atFullRadius_groupCost (difference : Int) :
    groupCost 0 2 difference = 2 * min difference 0 := by
  by_cases nonnegative : 0 ≤ difference
  · simp [groupCost, endpoint, nonnegative, Int.min_eq_right nonnegative]
  · have nonpositive : difference ≤ 0 := by omega
    simp [groupCost, endpoint, nonnegative, Int.min_eq_left nonpositive]

theorem atFullRadius_pathGap_nonpos (differences : List Int) :
    (differences.map (groupCost 0 2)).sum ≤ 0 := by
  induction differences with
  | nil => simp
  | cons difference tail ih =>
      simp only [List.map_cons, List.sum_cons, atFullRadius_groupCost]
      have := Int.min_le_right difference 0
      omega

theorem atFullRadius_pathGap_lt_zero_iff (differences : List Int) :
    (differences.map (groupCost 0 2)).sum < 0 ↔
      ∃ difference, ∃ _ : difference ∈ differences, difference < 0 := by
  induction differences with
  | nil => simp
  | cons difference tail ih =>
      simp only [List.map_cons, List.sum_cons, List.exists_mem_cons,
        atFullRadius_groupCost difference]
      rw [← ih]
      have tailNonpositive := atFullRadius_pathGap_nonpos tail
      by_cases nonnegative : 0 ≤ difference
      · rw [Int.min_eq_right nonnegative]
        omega
      · rw [Int.min_eq_left (show difference ≤ 0 by omega)]
        omega

#print axioms minimum_pathGap
#print axioms symmetricGroupCost
#print axioms singleSharedArc_increment
#print axioms sharedEndpoint_correction
#print axioms atFullRadius_pathGap_lt_zero_iff

end GroupedShortestPath
