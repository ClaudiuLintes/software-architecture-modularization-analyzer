package app.proiectlicenta.dependencyOutputter.javaLanguage.objects;

import app.proiectlicenta.dependencyOutputter.javaLanguage.enums.FeatureType;
import app.proiectlicenta.dependencyOutputter.javaLanguage.interfaces.DependencyOutput;

import java.util.Arrays;
import java.util.HashMap;
import java.util.List;

public class DependencyOutputImpl implements DependencyOutput {

    private HashMap<FeatureType, Integer> dependencyOutputMap;

    public DependencyOutputImpl() {
        initializeDependencyOutputMap();
    }

    public void initializeDependencyOutputMap(){
        dependencyOutputMap = new HashMap<>();
        List<Integer> scores = Arrays.asList(1,2,5,4,1);

        FeatureType[] features = FeatureType.values();
        for(int i = 0; i < features.length; i++){
            dependencyOutputMap.put(features[i], scores.get(i));
        }
    }

    public void outputToCSV(String currentClassName, String outboundClassName, String outboundDependencyScore, FeatureType outboundFeatureType, String outboundFeatureName){
        return;
    }

}
