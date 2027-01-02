class Rates {
    boolean free(int n) { return n < 720; }
    boolean free(String n) {return free(Integer.parseInt(n));}
    int fee(int n) { return 4; }
    int limit() { return 2; }
    void retired() {}
}
