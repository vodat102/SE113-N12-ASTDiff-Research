import java.nio.file.*;
import java.util.*;
import javax.tools.*;
import com.sun.source.tree.*;
import com.sun.source.util.*;

/** Syntax-only pilot using the JDK's built-in Java parser. Never loads target classes. */
public class ChangeSlice {
    record Method(String signature, long line, String text, List<String> params,
                  List<String> operators, List<String> calls) {}
    static Map<String,Method> read(Path file) throws Exception {
        JavaCompiler cc=ToolProvider.getSystemJavaCompiler();
        DiagnosticCollector<JavaFileObject> errors=new DiagnosticCollector<>();
        Map<String,Method> methods=new TreeMap<>();
        try (StandardJavaFileManager fm=cc.getStandardFileManager(errors,null,null)) {
            JavacTask task=(JavacTask)cc.getTask(null,fm,errors,List.of("-proc:none"),null,
                                                fm.getJavaFileObjects(file.toFile()));
            for (CompilationUnitTree unit:task.parse()) {
                var pos=Trees.instance(task).getSourcePositions();
                new TreeScanner<Void,String>() {
                    public Void visitClass(ClassTree cls,String prefix) {
                        return super.visitClass(cls,prefix+cls.getSimpleName()+".");
                    }
                    public Void visitMethod(MethodTree m,String prefix) {
                        String key=prefix+m.getName()+"("+String.join(",",m.getParameters().stream()
                            .map(p->p.getType().toString()).toList())+")";
                        List<String> ops=new ArrayList<>(),calls=new ArrayList<>();
                        new TreeScanner<Void,Void>() {
                            public Void visitBinary(BinaryTree b,Void v) {
                                ops.add(b.getKind().name());
                                return super.visitBinary(b,v);
                            }
                            public Void visitMethodInvocation(MethodInvocationTree call,Void v) {
                                calls.add(call.getMethodSelect().toString());
                                return super.visitMethodInvocation(call,v);
                            }
                        }.scan(m.getBody(),null);
                        long line=unit.getLineMap().getLineNumber(pos.getStartPosition(unit,m));
                        var info=new Method(key,line,m.toString(),
                            m.getParameters().stream().map(p->p.getName().toString()).toList(),ops,calls);
                        if(methods.put(key,info)!=null) throw new IllegalArgumentException("Duplicate "+key);
                        return null;
                    }
                }.scan(unit,"");
            }
        }
        if(errors.getDiagnostics().stream().anyMatch(d->d.getKind()==Diagnostic.Kind.ERROR))
            throw new IllegalArgumentException("Check input syntax: "+file);
        return methods;
    }
    static String field(Object value) {
        return value==null?"":value.toString().replace("\t"," ").replace("\n"," ");
    }
    public static void main(String[] args) throws Exception {
        var left=read(Path.of(args[0]));
        var right=read(Path.of(args[1]));
        Set<String> keys=new TreeSet<>(left.keySet());
        keys.addAll(right.keySet());
        System.out.println("operation\tsignature\told_line\tnew_line\tparams\told_ops\tnew_ops\tcalls\told_tree\tnew_tree");
        for(String k:keys) {
            Method a=left.get(k),b=right.get(k);
            if (a!=null && b!=null && a.text.equals(b.text)) continue;
            String tag=a==null?"INSERT":b==null?"DELETE":"MODIFY";
            Method main=b!=null?b:a;
            System.out.println(String.join("\t",tag,k,field(a==null?null:a.line),field(b==null?null:b.line),
                    field(main.params),field(a==null?null:a.operators),field(b==null?null:b.operators),
                    field(main.calls),field(a==null?null:a.text),field(b==null?null:b.text)));
        }
    }
}
