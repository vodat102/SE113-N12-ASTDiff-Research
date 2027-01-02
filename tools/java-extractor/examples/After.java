class Rates {
    boolean free(int n) { return n <= 720; }
    // Only layout and comment differences in the String overload.
    boolean free(String n) {
        return free( Integer.parseInt(n) );
    }
    int fee(int n) { if (free(n)) return 0; return 4; }
    int limit() { return 3; }
    void added() {}
}
