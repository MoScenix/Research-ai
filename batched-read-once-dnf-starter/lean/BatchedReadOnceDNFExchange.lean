import Std

namespace BatchedReadOnceDNF

/-- Difference in expected continuation costs when the fully queried item
is exchanged with a shorter item at the same current batch cost. -/
theorem prefix_exchange_difference (u v q alpha beta : Rat) :
    (1 - v * q) * (u * alpha + (1 - u) * beta) -
      (1 - u * q) * (v * alpha + (1 - v) * beta) =
      (u - v) * (alpha - (1 - q) * beta) := by
  grind

/-- The exchange improves the batch whenever restricting the remaining item
to a false assignment gives the stated bound on continuation costs. -/
theorem prefix_exchange_nonincrease (u v q alpha beta : Rat)
    (probabilityOrder : v ≤ u) (restrictionBound : (1 - q) * beta ≤ alpha) :
    (1 - u * q) * (v * alpha + (1 - v) * beta) ≤
      (1 - v * q) * (u * alpha + (1 - u) * beta) := by
  have diff_nonnegative : 0 ≤ (u - v) * (alpha - (1 - q) * beta) :=
    Rat.mul_nonneg (by grind) (by grind)
  have exchange := prefix_exchange_difference u v q alpha beta
  grind

#print axioms prefix_exchange_difference
#print axioms prefix_exchange_nonincrease

end BatchedReadOnceDNF
