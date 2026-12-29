Recognizer EndsWithOne {
    start q0
    accept q1
    transition q0, '0' -> q0
    transition q0, '1' -> q1
    transition q1, '0' -> q0
    transition q1, '1' -> q1
}

Modifier FlipZeros {
    start m0
    transition m0, '0' -> m0, '1'
    transition m0, '1' -> m0, '1'
}

run EndsWithOne("101")
run EndsWithOne("100")
run EndsWithOne(FlipZeros("100"))
