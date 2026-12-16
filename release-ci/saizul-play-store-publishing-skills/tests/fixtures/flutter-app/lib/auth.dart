Future<void> signUp(String email, String password) async {
  await FirebaseAuth.instance.createUserWithEmailAndPassword(email: email, password: password);
}
