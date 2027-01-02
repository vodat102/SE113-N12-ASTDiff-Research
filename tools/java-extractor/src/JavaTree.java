import com.github.javaparser.*;
import com.github.javaparser.ast.*;
import com.github.javaparser.ast.body.*;
import com.github.javaparser.ast.expr.*;
import com.github.javaparser.ast.stmt.*;
import com.github.javaparser.metamodel.PropertyMetaModel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.io.*;
import java.util.*;
import java.util.stream.Collectors;

/** Source-only frontend. Reads file names from stdin, emits one tree per line.
 * No symbol resolution, class loading of targets or annotation processing. */
public class JavaTree {
    static String quote(String s) {
        StringBuilder b=new StringBuilder("\"");
        for(int i=0;i<s.length();i++){
            char c=s.charAt(i);
            if(c=='"' || c=='\\') b.append('\\').append(c);
            else if(c<32 || Character.isSurrogate(c)) b.append(String.format("\\u%04x",(int)c));
            else b.append(c);
        }
        return b.append('"').toString();
    }
    static String pos(Range r) {
        return "["+r.begin.line+","+r.begin.column+","+r.end.line+","+r.end.column+"]";
    }
    static String op(Node n) {
        if(n instanceof BinaryExpr x) return x.getOperator().asString();
        if(n instanceof UnaryExpr x) return x.getOperator().asString();
        if(n instanceof AssignExpr x) return x.getOperator().asString();
        return null;
    }
    static void emit(Object x,StringBuilder b) {
        if(x==null){b.append("null");return;}
        if(x instanceof Optional<?> v){emit(v.orElse(null),b);return;}
        if(x instanceof NodeList<?> v){
            b.append('[');
            for(int i=0;i<v.size();i++){if(i>0)b.append(',');emit(v.get(i),b);}
            b.append(']');return;
        }
        if(!(x instanceof Node n)){b.append(quote(x.toString()));return;}
        b.append("{\"k\":").append(quote(n.getClass().getSimpleName()));
        n.getRange().ifPresent(r->b.append(",\"r\":").append(pos(r)));
        if(n instanceof Parameter p)
            b.append(",\"typeText\":").append(quote(p.getType().asString()+(p.isVarArgs()?"...":"")));
        String operator=op(n);
        if(operator!=null) {
            b.append(",\"op\":").append(quote(operator));
            if(n.getTokenRange().isPresent()){
                Range lhs = n instanceof BinaryExpr bin ? bin.getLeft().getRange().orElse(null) :
                    n instanceof AssignExpr ass ? ass.getTarget().getRange().orElse(null) : null;
                for(JavaToken t:n.getTokenRange().get()){
                    if(!operator.equals(t.getText())||t.getRange().isEmpty())continue;
                    Range span=t.getRange().get();
                    if(lhs!=null && !span.begin.isAfter(lhs.end))continue;
                    if(n instanceof UnaryExpr u && u.getOperator().isPostfix() && !span.end.equals(n.getRange().get().end))continue;
                    b.append(",\"opRange\":").append(pos(span));break;
                }
            }
        }
        b.append(",\"p\":{");
        boolean sep=false;
        for(PropertyMetaModel a:n.getMetaModel().getAllPropertyMetaModels()){
            if(a.getName().equals("comment"))continue;
            if(sep)b.append(',');sep=true;
            b.append(quote(a.getName())).append(':');
            emit(a.getValue(n),b);
        }
        b.append("}}");
    }
    public static void main(String[] args)throws Exception{
        var parser=new JavaParser(new ParserConfiguration()
                .setLanguageLevel(ParserConfiguration.LanguageLevel.JAVA_21)
                .setTabSize(1).setAttributeComments(false).setStoreTokens(true));
        var in=new BufferedReader(new InputStreamReader(System.in,StandardCharsets.UTF_8));
        var out=new PrintWriter(new OutputStreamWriter(System.out,StandardCharsets.UTF_8),true);
        for(String path;(path=in.readLine())!=null;){
            try{
                String code=Files.readString(Path.of(path),StandardCharsets.UTF_8);
                if(code.startsWith("\ufeff"))code=code.substring(1);
                var result=parser.parse(code);
                if(!result.isSuccessful() || result.getResult().isEmpty())
                    throw new IllegalArgumentException(result.getProblems().get(0).getVerboseMessage());
                var root=result.getResult().get();
                StringBuilder b=new StringBuilder("{\"comments\":[");
                boolean sep=false;
                for(JavaToken token:root.getTokenRange().get()){
                    if(!token.getCategory().isComment()||token.getRange().isEmpty())continue;
                    if(sep)b.append(',');sep=true;
                    b.append(pos(token.getRange().get()));
                }
                b.append("],\"tree\":");emit(root,b);
                out.println(b.append('}'));
            }catch(Exception ex){out.println("{\"error\":"+quote(ex.toString())+"}");}
        }
    }
}
