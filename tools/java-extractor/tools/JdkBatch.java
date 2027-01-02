import javax.tools.*;
import com.sun.source.tree.*;
import com.sun.source.util.*;
import java.util.*;
import java.nio.file.*;
import java.io.*;
class JdkBatch {
    public static void main(String[] args)throws Exception {
        for(String path:Files.readAllLines(Path.of(args[0]))){
            System.out.println(">>> "+Path.of(path).getFileName());
            try{ChangeSlice.main(new String[]{path+"/before.java",path+"/after.java"});}
            catch(Exception e){System.out.println("ERROR "+e);}
        }
    }
}
