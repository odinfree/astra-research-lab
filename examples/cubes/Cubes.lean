import Std

def cubeResidue (x : Fin 7) : Nat := x.val ^ 3 % 7

theorem cubeImage :
    (∀ x : Fin 7, cubeResidue x = 0 ∨ cubeResidue x = 1 ∨ cubeResidue x = 6) ∧
    cubeResidue 0 = 0 ∧ cubeResidue 1 = 1 ∧ cubeResidue 3 = 6 := by
  decide

/-- info: 'cubeImage' depends on axioms: [propext] -/
#guard_msgs in
#print axioms cubeImage
